using System.Globalization;
using System.Reflection;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using System.Xml.Linq;
using Circuit;
using ComputerAlgebra;
using Util;
using LsCircuit = global::Circuit.Circuit;

namespace PedalDesigner.Core;

/// <summary>One finding of the pre-flight checks: a stable code (plan/DECISIONS.md D-007), a plain-English message that
/// names the components, and the ids of the elements at fault in the document (empty when none is singled out).</summary>
public sealed record PreflightProblem(string Code, string Message, IReadOnlyList<string> Elements)
{
    public JsonObject ToJson()
    {
        var elements = new JsonArray();
        foreach (string id in Elements)
            elements.Add(id);
        return new JsonObject { ["code"] = Code, ["message"] = Message, ["elements"] = elements };
    }
}

/// <summary>The findings of <see cref="Preflight.Run"/>: errors stop a simulation, warnings do not.</summary>
public sealed record PreflightResult(IReadOnlyList<PreflightProblem> Errors, IReadOnlyList<PreflightProblem> Warnings)
{
    public JsonObject ToJson()
    {
        var errors = new JsonArray();
        foreach (PreflightProblem p in Errors)
            errors.Add(p.ToJson());
        var warnings = new JsonArray();
        foreach (PreflightProblem p in Warnings)
            warnings.Add(p.ToJson());
        return new JsonObject { ["errors"] = errors, ["warnings"] = warnings };
    }
}

/// <summary>
/// The pre-flight checks of D-007: what LiveSPICE's own build check reports (passed in as the result of the server's
/// <c>circuit.check</c>, so that Core never refers to the server), plus a missing Ground, Input or Speaker, a node with
/// no DC path to ground, a source shorted to ground, a property that is not a number, a DC operating point that cannot
/// be solved, and a transistor that is cut off at it. Nothing here runs a simulation.
/// </summary>
public static class Preflight
{
    /// <summary>The collector current, in amperes, below which a BJT counts as cut off (D-007).</summary>
    public const double CutoffCurrent = 1e-6;

    /// <summary>
    /// Checks <paramref name="schematic"/> (a schematic root element with <c>Element</c> children).
    /// <paramref name="circuitCheck"/> is the result of <c>circuit.check</c> for the same elements, and
    /// <paramref name="elementIds"/> gives the document id of each <c>Element</c> in order (a position in the file,
    /// "#n", when it is null or short).
    /// </summary>
    public static PreflightResult Run(XElement schematic, JsonObject circuitCheck, IReadOnlyList<string>? elementIds = null)
    {
        var errors = new List<PreflightProblem>();
        var warnings = new List<PreflightProblem>();
        foreach (JsonNode? node in circuitCheck["errors"] as JsonArray ?? new JsonArray())
            errors.Add(FromCheck(node, error: true));
        foreach (JsonNode? node in circuitCheck["warnings"] as JsonArray ?? new JsonArray())
            warnings.Add(FromCheck(node, error: false));

        // The same schematic as circuit.check builds, to look inside it.
        var ids = new Dictionary<Element, string>();
        var built = new List<Element>();
        int index = 0;
        foreach (XElement xml in schematic.Elements("Element"))
        {
            string id = elementIds != null && index < elementIds.Count ? elementIds[index] : $"#{index}";
            index++;
            try
            {
                Element element = Element.Deserialize(xml);
                ids[element] = id;
                built.Add(element);
            }
            catch (Exception)
            {
                // circuit.check has reported it.
            }
        }

        var sch = new Schematic(new NullLog(), built);
        LsCircuit circuit = sch.Circuit;
        string IdOf(Component component) => component.Tag is Element element && ids.TryGetValue(element, out string? id) ? id : "";
        IReadOnlyList<string> IdsOf(IEnumerable<Component> components) =>
            components.Select(IdOf).Where(i => i.Length > 0).Distinct(StringComparer.Ordinal).ToList();
        List<Component> all = Flatten(circuit.Components).ToList();

        if (!all.OfType<Ground>().Any())
            errors.Add(new PreflightProblem("NO_GROUND",
                "The circuit has no Ground. Add a Ground symbol and connect it to the 0 V side of the circuit.", Array.Empty<string>()));
        if (!all.OfType<Input>().Any())
            errors.Add(new PreflightProblem("NO_INPUT",
                "The circuit has no Input. Add an Input symbol where the guitar signal enters.", Array.Empty<string>()));
        if (!all.OfType<Speaker>().Any())
            errors.Add(new PreflightProblem("NO_OUTPUT",
                "The circuit has no Speaker. Add a Speaker symbol where the signal leaves.", Array.Empty<string>()));

        errors.AddRange(InvalidValues(all, IdOf));
        errors.AddRange(Topology(circuit.Components.ToList(), IdOf, IdsOf));

        if (errors.Count == 0)
        {
            // Only a circuit that has passed everything above is solved, and only for its DC operating point.
            var log = new RecordingLog();
            TransientSolution? solution = null;
            try
            {
                sch.Build(new NullLog());
                solution = TransientSolution.Solve(circuit.Analyze(), Constant.New(1.0 / (48000 * 8)), log);
            }
            catch (Exception ex)
            {
                errors.Add(new PreflightProblem("SOLVE_FAILED",
                    "The circuit could not be solved: " + ex.Message, Array.Empty<string>()));
            }
            if (log.Warnings.Any(w => w.Contains("Failed to find partition initial conditions", StringComparison.Ordinal)))
            {
                errors.Add(new PreflightProblem("DC_NOT_CONVERGED",
                    "The DC operating point of the circuit could not be solved, so a simulation would not start from a steady state. "
                    + "Check the biasing and the supply, and that every node has a DC path to ground.", Array.Empty<string>()));
            }
            else if (solution != null)
            {
                warnings.AddRange(CutOffTransistors(all, solution, IdOf));
            }
        }

        return new PreflightResult(errors, warnings);
    }

    private static IEnumerable<Component> Flatten(IEnumerable<Component> components)
    {
        foreach (Component component in components)
        {
            yield return component;
            if (component is LsCircuit inner)
                foreach (Component nested in Flatten(inner.Components))
                    yield return nested;
        }
    }

    // circuit.check's problems have a message and element ids; their code is read from the message.
    private static PreflightProblem FromCheck(JsonNode? node, bool error)
    {
        string message = node?["message"]?.GetValue<string>() ?? "";
        var elements = new List<string>();
        if (node?["elements"] is JsonArray array)
            foreach (JsonNode? e in array)
                if (e?.GetValue<string>() is string s && s.Length > 0)
                    elements.Add(s);
        string code;
        if (message.StartsWith("Unconnected terminal", StringComparison.Ordinal))
            code = "UNCONNECTED_TERMINAL";
        else if (message.Contains("is not unique", StringComparison.Ordinal))
            code = "DUPLICATE_NAME";
        else
            code = error ? "BUILD_ERROR" : "BUILD_WARNING";
        return new PreflightProblem(code, message, elements);
    }

    // Property classes of D-007: a quantity must evaluate to a finite constant (at t = 0, as a source's voltage may
    // depend on time), except an impedance, which may be infinite. Enumerations and text are not checked.
    private static IEnumerable<PreflightProblem> InvalidValues(IEnumerable<Component> components, Func<Component, string> idOf)
    {
        foreach (Component component in components)
        {
            // A pot's position is a plain number, not a Quantity: NaN, infinity or a value outside 0..1 is as invalid as a bad value.
            if (component is IPotControl potControl && (!double.IsFinite(potControl.PotValue) || potControl.PotValue < 0 || potControl.PotValue > 1))
            {
                string potId = idOf(component);
                yield return new PreflightProblem("INVALID_VALUE",
                    $"{component.GetType().Name} {component.Name}: the position is {potControl.PotValue.ToString(CultureInfo.InvariantCulture)}, which is not a number from 0 to 1.",
                    potId.Length > 0 ? new[] { potId } : Array.Empty<string>());
            }
            foreach (PropertyInfo property in component.GetType().GetProperties(BindingFlags.Instance | BindingFlags.Public))
            {
                if (property.GetCustomAttribute<Serialize>() == null || property.PropertyType != typeof(Quantity))
                    continue;
                if (property.GetValue(component) is not Quantity quantity)
                    continue;
                bool infinityAllowed = property.Name == "Impedance";
                string text = "";
                bool valid;
                try
                {
                    Expression expression = (Expression)quantity;
                    text = expression.ToString();
                    Expression value = expression.Evaluate(Component.t, 0);
                    valid = value is Constant && IsAcceptable((double)value, infinityAllowed);
                }
                catch (Exception)
                {
                    valid = false;
                }
                if (!valid)
                {
                    string id = idOf(component);
                    yield return new PreflightProblem("INVALID_VALUE",
                        $"{component.GetType().Name} {component.Name}: {property.Name} is '{text}', which is not a number with a unit. "
                        + "Enter a value such as 4k7, 100n or 2.2 uF.",
                        id.Length > 0 ? new[] { id } : Array.Empty<string>());
                }
            }
        }
    }

    private static bool IsAcceptable(double value, bool infinityAllowed) =>
        !double.IsNaN(value) && (infinityAllowed || !double.IsInfinity(value));

    // NO_DC_PATH and SHORTED_SOURCE, on the top level of the circuit. Terminals are joined into DC-connected groups
    // through everything that conducts at DC (every component but a capacitor; an embedded circuit counts as
    // conducting, which can only hide a fault, never invent one). A Rail is joined to ground, as it is wired.
    private static IEnumerable<PreflightProblem> Topology(IReadOnlyList<Component> top, Func<Component, string> idOf,
        Func<IEnumerable<Component>, IReadOnlyList<string>> idsOf)
    {
        var parent = new Dictionary<object, object>();
        object Find(object x)
        {
            if (!parent.TryGetValue(x, out object? p))
            {
                parent[x] = x;
                return x;
            }
            while (!ReferenceEquals(p, parent[p]))
            {
                parent[p] = parent[parent[p]];
                p = parent[p];
            }
            return p;
        }
        void Join(object a, object b) => parent[Find(a)] = Find(b);
        // A terminal on no node is a node of its own.
        object KeyOf(Terminal terminal) => (object?)terminal.ConnectedTo ?? terminal;

        List<object> ground = top.OfType<Ground>().SelectMany(g => g.Terminals).Select(KeyOf).ToList();
        if (ground.Count == 0)
            yield break;
        foreach (object g in ground.Skip(1))
            Join(ground[0], g);

        foreach (Component component in top)
        {
            List<object> keys = component.Terminals.Select(KeyOf).ToList();
            foreach (object key in keys)
                Find(key);
            if (component is Capacitor)
                continue;
            for (int i = 1; i < keys.Count; i++)
                Join(keys[0], keys[i]);
            if (component is Rail && keys.Count > 0)
                Join(keys[0], ground[0]);
        }

        foreach (Component component in top)
        {
            // A Rail wired to ground, or a voltage source with both terminals on one node.
            if (component is Rail rail && rail.Terminals.Any(t => ground.Any(g => ReferenceEquals(KeyOf(t), g))))
                yield return Shorted(component, idOf);
            else if (component is VoltageSource source)
            {
                List<object> keys = source.Terminals.Select(KeyOf).ToList();
                if (keys.Count == 2 && ReferenceEquals(keys[0], keys[1]))
                    yield return Shorted(component, idOf);
            }
        }

        object groundRoot = Find(ground[0]);
        var groups = new Dictionary<object, List<Component>>();
        foreach (Component component in top)
        {
            foreach (Terminal terminal in component.Terminals)
            {
                object root = Find(KeyOf(terminal));
                if (ReferenceEquals(root, Find(groundRoot)))
                    continue;
                if (!groups.TryGetValue(root, out List<Component>? members))
                    groups[root] = members = new List<Component>();
                if (!members.Contains(component))
                    members.Add(component);
            }
        }
        foreach (List<Component> members in groups.Values)
        {
            string names = string.Join(", ", members.Select(m => m.Name));
            yield return new PreflightProblem("NO_DC_PATH",
                $"There is no DC path to ground from {names}: they are joined to the rest of the circuit only through capacitors, "
                + "or not at all. Connect them to ground through a resistor, or check the wiring.",
                idsOf(members));
        }
    }

    private static PreflightProblem Shorted(Component component, Func<Component, string> idOf)
    {
        string id = idOf(component);
        return new PreflightProblem("SHORTED_SOURCE",
            $"{component.GetType().Name} {component.Name} has its terminals on the same node, so it is short-circuited. "
            + "Connect it to the supply side of the circuit, not to ground.",
            id.Length > 0 ? new[] { id } : Array.Empty<string>());
    }

    private static IEnumerable<PreflightProblem> CutOffTransistors(IEnumerable<Component> all, TransientSolution solution,
        Func<Component, string> idOf)
    {
        foreach (BipolarJunctionTransistor transistor in all.OfType<BipolarJunctionTransistor>())
        {
            string unknown = "i" + transistor.Name + "c";
            foreach (Arrow arrow in solution.InitialConditions)
            {
                string left = arrow.Left.ToString();
                int bracket = left.IndexOf('[');
                string head = bracket < 0 ? left : left.Substring(0, bracket);
                if (head != unknown && !head.EndsWith("." + unknown, StringComparison.Ordinal))
                    continue;
                double current;
                try
                {
                    if (arrow.Right is not Constant)
                        continue;
                    current = (double)arrow.Right;
                }
                catch (Exception)
                {
                    continue;
                }
                if (Math.Abs(current) < CutoffCurrent)
                {
                    string id = idOf(transistor);
                    yield return new PreflightProblem("BJT_CUTOFF",
                        $"Transistor {transistor.Name} is cut off at the DC operating point: its collector current is "
                        + $"{current.ToString("G3", CultureInfo.InvariantCulture)} A, so it will not amplify. Check its biasing.",
                        id.Length > 0 ? new[] { id } : Array.Empty<string>());
                }
                break;
            }
        }
    }

    private sealed class RecordingLog : ILog
    {
        public List<string> Warnings { get; } = new();

        public void WriteLine(MessageType type, string text, params object[] format)
        {
            if (type != MessageType.Warning && type != MessageType.Error)
                return;
            string line;
            try
            {
                line = format.Length > 0 ? string.Format(CultureInfo.InvariantCulture, text, format) : text;
            }
            catch (FormatException)
            {
                line = text;
            }
            Warnings.Add(line);
        }

        public void WriteLines(MessageType type, IEnumerable<string> lines)
        {
            foreach (string line in lines)
                WriteLine(type, line.Replace("{", "{{").Replace("}", "}}"));
        }
    }
}
