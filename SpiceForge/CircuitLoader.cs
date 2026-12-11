using Circuit;
using ComputerAlgebra;
using Util;
using Expression = ComputerAlgebra.Expression;

// LiveSPICE marks its on/off Switch obsolete (single-pole multi-throw switches replace it), but older schematics
// still contain it, so it's handled here deliberately.
#pragma warning disable CS0612

namespace SpiceForge;

/// <summary>A schematic loaded and extracted, ready to build an engine from.</summary>
public sealed class LoadedCircuit
{
    /// <summary>The circuit the system was extracted from: with dynamic pots, the one whose pots were replaced.</summary>
    public required Circuit.Circuit Circuit { get; init; }

    /// <summary>The extracted system the engines run.</summary>
    public required ExtractedSystem System { get; init; }

    /// <summary>
    /// LiveSPICE's solution of the circuit with its pots at their schematic positions. The engines use it for their
    /// stopping rule and DC start, and LiveSPICE's own Simulation can run it for comparison.
    /// </summary>
    public required TransientSolution Solution { get; init; }

    /// <summary>The runtime parameters, one per pot or variable resistor; empty when pots are baked in.</summary>
    public required IReadOnlyList<PotParameter> Pots { get; init; }

    /// <summary>The switch contacts that are runtime parameters (one per throw); empty when switches are baked in.</summary>
    public IReadOnlyList<SwitchParameter> Switches { get; init; } = Array.Empty<SwitchParameter>();

    /// <summary>Every runtime parameter, as ExtractedSystem.RuntimeParameters and the engines' ParameterValues: the pots,
    /// then the switch contacts.</summary>
    public IReadOnlyList<RuntimeParameter> Parameters => Pots.Cast<RuntimeParameter>().Concat(Switches).ToArray();
}

/// <summary>Loads schematics the way every tool should, with pots as runtime parameters unless asked otherwise.</summary>
public static class CircuitLoader
{
    /// <summary>
    /// Loads and extracts a schematic at timestep <paramref name="h"/>. By default every pot and variable resistor
    /// becomes a runtime parameter (see <see cref="DynamicPots"/>), so pots can move while the circuit runs; with
    /// <paramref name="dynamicPots"/> false they are baked in. <paramref name="potPositions"/> sets wiper positions
    /// (0 to 1) in place of the schematic's, by pot name or group (case-insensitive); see <see cref="SetPots"/>.
    /// </summary>
    /// <remarks>Switches are runtime parameters too unless <paramref name="dynamicSwitches"/> is false (see
    /// <see cref="DynamicSwitches"/>); <paramref name="switchPositions"/> sets positions by switch name or group. With
    /// <paramref name="ignoreUnknownControls"/>, positions for names the schematic doesn't have, or out of range, are
    /// skipped instead of throwing (for restoring saved settings onto a schematic that may have changed).</remarks>
    public static LoadedCircuit Load(string schematicPath, Expression h, bool dynamicPots = true, ILog? log = null,
        IReadOnlyDictionary<string, double>? potPositions = null, bool dynamicSwitches = true,
        IReadOnlyDictionary<string, int>? switchPositions = null, bool ignoreUnknownControls = false) =>
        Load(l => BuildSchematic(schematicPath, l), h, dynamicPots, log, potPositions, dynamicSwitches, switchPositions, ignoreUnknownControls);

    /// <summary>
    /// Loads and extracts the circuit <paramref name="build"/> makes, as the overload taking a path does a schematic
    /// file: for a schematic held in memory, say. <paramref name="build"/> is called more than once, and must return a
    /// new, built circuit each time.
    /// </summary>
    public static LoadedCircuit Load(Func<ILog, Circuit.Circuit> build, Expression h, bool dynamicPots = true, ILog? log = null,
        IReadOnlyDictionary<string, double>? potPositions = null, bool dynamicSwitches = true,
        IReadOnlyDictionary<string, int>? switchPositions = null, bool ignoreUnknownControls = false)
    {
        log ??= new NullLog();
        Circuit.Circuit Build()
        {
            Circuit.Circuit built = build(log);
            if (potPositions != null)
                SetPots(built, potPositions, ignoreUnknownControls, log);
            if (switchPositions != null)
                SetSwitches(built, switchPositions, ignoreUnknownControls, log);
            return built;
        }

        Circuit.Circuit baked = Build();
        TransientSolution solution = TransientSolution.Solve(baked.Analyze(), h);

        Circuit.Circuit circuit = baked;
        IReadOnlyList<PotParameter> pots = Array.Empty<PotParameter>();
        IReadOnlyList<SwitchParameter> switches = Array.Empty<SwitchParameter>();
        if (dynamicPots || dynamicSwitches)
        {
            // LiveSPICE's solve needs the pots and switches baked in, so the dynamic circuit is a second copy.
            circuit = Build();
            if (dynamicPots)
                pots = DynamicPots.Replace(circuit);
            if (dynamicSwitches)
                switches = DynamicSwitches.Replace(circuit);
            if (pots.Count == 0 && switches.Count == 0)
                circuit = baked;
        }

        return new LoadedCircuit
        {
            Circuit = circuit,
            System = Extractor.Extract(circuit.Analyze(), h, pots.Cast<RuntimeParameter>().Concat(switches).ToArray()),
            Solution = solution,
            Pots = pots,
            Switches = switches,
        };
    }

    /// <summary>
    /// Sets wiper positions (0 to 1) by pot name or group, case-insensitively, including inside subcircuits, where a pot is
    /// named by its instance path ("X1/Treble") and a group by its name under the same path. A group sets every pot in it,
    /// so ganged pots move together. Throws if a name matches no pot or a position is out of range, unless
    /// <paramref name="ignoreUnknown"/>, which skips them. A bare name ("Treble") matches only a control at the top of the
    /// schematic, with one exception, for saved positions (<paramref name="ignoreUnknown"/>) written before controls were
    /// qualified: a bare name that is the last part of exactly one qualified control sets that control, and one that fits
    /// several is skipped and reported to <paramref name="log"/>, so nothing is ganged by accident (D-006).
    /// </summary>
    public static void SetPots(Circuit.Circuit circuit, IReadOnlyDictionary<string, double> positions, bool ignoreUnknown = false, ILog? log = null)
    {
        var pots = PotsOf(circuit).ToList();
        foreach ((string name, double position) in positions)
        {
            var matches = pots.Where(p => string.Equals(p.Name, name, StringComparison.OrdinalIgnoreCase)
                || (!string.IsNullOrEmpty(p.Group) && string.Equals(p.Group, name, StringComparison.OrdinalIgnoreCase))).ToList();
            if (matches.Count == 0 && ignoreUnknown)
                matches = BareMatches(name, pots.Select(p => (string.IsNullOrEmpty(p.Group) ? p.Name : p.Group, p)).ToList(), "pot", log);
            if (ignoreUnknown && (matches.Count == 0 || !(position >= 0 && position <= 1)))
                continue;
            if (!(position >= 0 && position <= 1))
                throw new ArgumentException($"Pot '{name}' position {position} isn't between 0 and 1.");
            if (matches.Count == 0)
                throw new ArgumentException($"No pot or pot group is named '{name}'. The pots are: "
                    + (pots.Count == 0 ? "(none)" : string.Join(", ", PotNames(circuit))) + ".");
            foreach (var pot in matches)
                pot.Control.PotValue = position;
        }
    }

    // The controls whose qualified name ends in the bare name given, when exactly one control does; none, with a log line,
    // when several do. Each item pairs a control's qualified name with the thing that carries it.
    private static List<T> BareMatches<T>(string name, List<(string Control, T Item)> all, string kind, ILog? log)
    {
        static string Bare(string qualified) => qualified.Substring(qualified.LastIndexOf('/') + 1);
        var fits = all.Where(c => c.Control.Contains('/') && string.Equals(Bare(c.Control), name, StringComparison.OrdinalIgnoreCase)).ToList();
        string[] controls = fits.Select(c => c.Control).Distinct(StringComparer.OrdinalIgnoreCase).ToArray();
        if (controls.Length > 1)
            log?.WriteLine(MessageType.Warning, "A saved {0} position for '{1}' fits more than one control ({2}), so it was not applied. Controls inside blocks are now named by their instance, as X1/{1}.",
                kind, name, string.Join(", ", controls));
        return controls.Length == 1 ? fits.Select(c => c.Item).ToList() : new List<T>();
    }

    /// <summary>
    /// Sets switch positions by switch name or group (qualified as for <see cref="SetPots"/>), case-insensitively, including
    /// inside subcircuits: for a multi-throw switch the throw it connects (from 0), for an on/off switch 0 open or 1 closed.
    /// Throws if a name matches no switch or a position is out of range, unless <paramref name="ignoreUnknown"/>, which skips
    /// them; saved positions with bare names are read as <see cref="SetPots"/> reads them.
    /// </summary>
    public static void SetSwitches(Circuit.Circuit circuit, IReadOnlyDictionary<string, int> positions, bool ignoreUnknown = false, ILog? log = null)
    {
        var all = SwitchesOf(circuit).ToList();
        foreach ((string name, int position) in positions)
        {
            var found = all.Where(sw => string.Equals(sw.Name, name, StringComparison.OrdinalIgnoreCase)
                || (!string.IsNullOrEmpty(sw.Group) && string.Equals(sw.Group, name, StringComparison.OrdinalIgnoreCase))).ToList();
            if (found.Count == 0 && ignoreUnknown)
                found = BareMatches(name, all.Select(sw => (string.IsNullOrEmpty(sw.Group) ? sw.Name : sw.Group, sw)).ToList(), "switch", log);
            var matches = found.Select(sw => sw.Switch).ToList();
            if (ignoreUnknown && (matches.Count == 0
                || matches.Any(sw => position < 0 || position >= (sw is SinglePoleSwitch pole ? pole.Throws.Length : 2))))
                continue;
            if (matches.Count == 0)
                throw new ArgumentException($"No switch or switch group is named '{name}'. The switches are: "
                    + (all.Count == 0 ? "(none)" : string.Join(", ", all.Select(sw => string.IsNullOrEmpty(sw.Group) ? sw.Name : sw.Group).Distinct())) + ".");
            foreach (Component sw in matches)
            {
                int count = sw is SinglePoleSwitch pole ? pole.Throws.Length : 2;
                if (position < 0 || position >= count)
                    throw new ArgumentException($"Switch '{name}' has positions 0 to {count - 1}, not {position}.");
                if (sw is SinglePoleSwitch multi)
                    multi.Position = position;
                else if (sw is Circuit.Switch single)
                    single.Closed = position == 1;
            }
        }
    }

    // Every switch, with its qualified name and its group qualified by the same instance path (empty for none).
    private static IEnumerable<(string Name, string Group, Component Switch)> SwitchesOf(Circuit.Circuit circuit, string prefix = "")
    {
        foreach (Component component in circuit.Components)
        {
            if (component is Circuit.Circuit inner)
                foreach (var sw in SwitchesOf(inner, prefix + inner.Name + "/"))
                    yield return sw;
            else if (component is SinglePoleSwitch pole)
                yield return (prefix + component.Name, string.IsNullOrEmpty(pole.Group) ? "" : prefix + pole.Group, component);
            else if (component is Circuit.Switch)
                yield return (prefix + component.Name, "", component);
        }
    }

    /// <summary>The names to set pots by: each group once, and each ungrouped pot by its name, qualified by its instance path.</summary>
    public static IReadOnlyList<string> PotNames(Circuit.Circuit circuit) => PotsOf(circuit)
        .Select(p => string.IsNullOrEmpty(p.Group) ? p.Name : p.Group).Distinct(StringComparer.OrdinalIgnoreCase).ToList();

    private static IEnumerable<(string Name, string Group, IPotControl Control)> PotsOf(Circuit.Circuit circuit, string prefix = "")
    {
        foreach (Component component in circuit.Components)
        {
            if (component is Circuit.Circuit inner)
                foreach (var pot in PotsOf(inner, prefix + inner.Name + "/"))
                    yield return pot;
            else if (component is IPotControl control)
                yield return (prefix + component.Name, string.IsNullOrEmpty(control.Group) ? "" : prefix + control.Group, control);
        }
    }

    internal static Circuit.Circuit BuildSchematic(string schematicPath, ILog log)
    {
        Circuit.Circuit circuit = Schematic.Load(schematicPath, log).Build();
        circuit.Name = Path.GetFileNameWithoutExtension(schematicPath);
        return circuit;
    }
}
