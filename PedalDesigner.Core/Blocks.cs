using System.Text;
using System.Text.RegularExpressions;
using System.Xml.Linq;
using Circuit;
using Util;
using LsCircuit = global::Circuit.Circuit;

namespace PedalDesigner.Core;

/// <summary>A port of a captured block: its name and the point of the source schematic where the block met the rest of it.</summary>
public sealed record BlockPort(string Name, int X, int Y);

/// <summary>What <see cref="Blocks.Capture"/> made: the block's own schematic, and, when asked, the parent with the
/// selection replaced by one instance (named <see cref="Instance"/>) of the block.</summary>
public sealed record CaptureResult(string Name, string BlockXml, string? ReplacedXml, string? Instance, IReadOnlyList<BlockPort> Ports);

/// <summary>A block in the library folder.</summary>
public sealed record BlockInfo(string Name, string Path, int Ports);

/// <summary>
/// Blocks ("My Blocks", plan/DECISIONS.md D-006): a block is a LiveSPICE subcircuit schematic whose terminals are
/// <see cref="Port"/> components, and a placed block is an embedded <c>Circuit</c> component in its parent.
/// </summary>
public static class Blocks
{
    private static readonly Regex PortName = new(@"^[A-Za-z][A-Za-z0-9_]{0,31}\z", RegexOptions.CultureInvariant);

    /// <summary>
    /// Captures the components named in <paramref name="select"/> from <paramref name="schematic"/> (a schematic root
    /// element with <c>Element</c> children). Every connection between a selected terminal and anything not selected
    /// becomes a Port, named P1 to Pn by the (y, x) of the point where it leaves the selection, or by
    /// <paramref name="portNames"/>; connections on one node share a Port. A node that carries a Ground does not
    /// become a Port: the block gets a Ground of its own there, which is the same electrically. Input, Speaker and
    /// Port components cannot be captured. With <paramref name="replace"/> the result also holds the parent with the
    /// selection replaced by one instance of the block, wired to the same nodes.
    /// </summary>
    public static CaptureResult Capture(XElement schematic, IReadOnlyList<string> select, string name, bool replace,
        IReadOnlyList<string>? portNames = null)
    {
        NameRules.Check(name, "Block name");
        if (select.Count == 0)
            throw new InputException("Select at least one component to capture.");

        List<XElement> originals = schematic.Elements("Element").ToList();
        var parsed = new List<Element>();
        foreach (XElement xml in originals)
        {
            try
            {
                parsed.Add(Element.Deserialize(xml));
            }
            catch (Exception ex)
            {
                throw new InputException("The schematic could not be read: " + ex.Message, ex);
            }
        }
        var sch = new Schematic(new NullLog(), parsed);
        var xmlOf = new Dictionary<Element, XElement>();
        for (int i = 0; i < parsed.Count; i++)
            xmlOf[parsed[i]] = originals[i];
        List<Symbol> symbols = parsed.OfType<Symbol>().ToList();

        var selected = new List<Symbol>();
        foreach (string wanted in select.Distinct(StringComparer.Ordinal))
        {
            Symbol? symbol = symbols.FirstOrDefault(s => s.Component.Name == wanted);
            if (symbol == null)
                throw new InputException($"No component is named '{wanted}'.");
            if (symbol.Component is Input or Speaker or Port)
                throw new InputException($"{symbol.Component.TypeName} {wanted} is the circuit's own input, output or port and cannot go in a block.");
            selected.Add(symbol);
        }
        var selectedComponents = new HashSet<Component>(selected.Select(s => s.Component));

        // The nodes the selection touches, with the selected terminals on each.
        var insideAt = new Dictionary<Node, List<(Symbol Symbol, Terminal Terminal)>>();
        foreach (Symbol symbol in selected)
        {
            foreach (Terminal terminal in symbol.Terminals)
            {
                if (terminal.ConnectedTo == null)
                    continue;
                if (!insideAt.TryGetValue(terminal.ConnectedTo, out var list))
                    insideAt[terminal.ConnectedTo] = list = new List<(Symbol, Terminal)>();
                list.Add((symbol, terminal));
            }
        }
        bool IsGround(Node n) => n.Connected.Any(t => t.Owner is Ground);
        Coord PointOf(Node n) => insideAt[n].Select(e => e.Symbol.MapTerminal(e.Terminal)).OrderBy(c => c.y).ThenBy(c => c.x).First();

        List<Node> ground = insideAt.Keys.Where(IsGround).ToList();
        List<Node> boundary = insideAt.Keys
            .Where(n => !IsGround(n) && n.Connected.Any(t => !selectedComponents.Contains(t.Owner)))
            .OrderBy(n => PointOf(n).y).ThenBy(n => PointOf(n).x).ToList();
        var internalNodes = new HashSet<Node>(insideAt.Keys.Where(n => !IsGround(n) && !boundary.Contains(n)));
        if (boundary.Count == 0)
            throw new InputException("The selection is not connected to the rest of the circuit, so a block made of it would have no ports.");

        var names = new List<string>();
        if (portNames != null && portNames.Count > 0)
        {
            if (portNames.Count != boundary.Count)
                throw new InputException($"The selection has {boundary.Count} connection(s) to the rest of the circuit, but {portNames.Count} port name(s) were given.");
            foreach (string port in portNames)
            {
                if (!PortName.IsMatch(port) || names.Contains(port, StringComparer.OrdinalIgnoreCase))
                    throw new InputException($"Port name '{port}' is not allowed or is repeated: use a letter, then letters, digits or '_'.");
                names.Add(port);
            }
        }
        else
        {
            for (int k = 0; k < boundary.Count; k++)
                names.Add("P" + (k + 1));
        }
        foreach (string port in names)
            if (selected.Any(s => string.Equals(s.Component.Name, port, StringComparison.OrdinalIgnoreCase)))
                throw new InputException($"A selected component is already named '{port}', so a port cannot have that name. Rename the component or give port names.");

        var ports = new List<BlockPort>();
        for (int k = 0; k < boundary.Count; k++)
        {
            Coord point = PointOf(boundary[k]);
            ports.Add(new BlockPort(names[k], point.x, point.y));
        }

        string blockXml = BuildBlock(name, selected, selectedComponents, insideAt, ground, boundary, names, sch, xmlOf, PointOf, parsed);
        string? replacedXml = null;
        string? instanceName = null;
        if (replace)
        {
            (replacedXml, instanceName) = BuildReplaced(schematic, originals, parsed, symbols, selected, selectedComponents,
                insideAt, ground, boundary, internalNodes, names, PointOf);
        }
        return new CaptureResult(name, blockXml, replacedXml, instanceName, ports);
    }

    // The block's own schematic: the selected symbols, every wire of the nodes they touch, a Ground symbol where a
    // node is grounded, and a Port symbol at the point where each boundary node leaves the selection.
    private static string BuildBlock(string name, List<Symbol> selected, HashSet<Component> selectedComponents,
        Dictionary<Node, List<(Symbol Symbol, Terminal Terminal)>> insideAt, List<Node> ground, List<Node> boundary,
        List<string> names, Schematic sch, Dictionary<Element, XElement> xmlOf, Func<Node, Coord> pointOf, List<Element> parsed)
    {
        var root = new XElement("Schematic", new XAttribute("Name", name), new XAttribute("Description", ""), new XAttribute("PartNumber", ""));
        foreach (Symbol symbol in selected)
            root.Add(new XElement(xmlOf[symbol]));
        List<Wire> wires = sch.Wires.Where(w => w.Node != null && insideAt.ContainsKey(w.Node)).ToList();
        foreach (Wire wire in wires)
            root.Add(new XElement(xmlOf[wire]));

        var groundSymbols = new List<Symbol>();
        foreach (Node node in ground)
        {
            foreach (Terminal terminal in node.Connected)
            {
                if (terminal.Owner is Ground g && !selectedComponents.Contains(g) && g.Tag is Symbol groundSymbol
                    && !groundSymbols.Contains(groundSymbol) && wires.Any(w => w.IsConnectedTo(groundSymbol.MapTerminal(terminal))))
                {
                    groundSymbols.Add(groundSymbol);
                    root.Add(new XElement(xmlOf[groundSymbol]));
                }
            }
        }
        var portSymbols = new List<Symbol>();
        for (int k = 0; k < boundary.Count; k++)
        {
            var symbol = new Symbol(new Port { Name = names[k], Number = k + 1 }) { Position = pointOf(boundary[k]) };
            portSymbols.Add(symbol);
            root.Add(symbol.Serialize());
        }

        // The block read back must connect its terminals as the original did.
        var elements = root.Elements("Element").Select(Element.Deserialize).ToList();
        var check = new Schematic(new NullLog(), elements);
        List<Symbol> back = elements.OfType<Symbol>().ToList();
        var pairs = new List<(Terminal Old, Terminal New)>();
        for (int i = 0; i < selected.Count; i++)
        {
            Terminal[] olds = selected[i].Terminals.ToArray();
            Terminal[] news = back[i].Terminals.ToArray();
            for (int t = 0; t < olds.Length; t++)
                pairs.Add((olds[t], news[t]));
        }
        int portBase = selected.Count + groundSymbols.Count;
        for (int k = 0; k < boundary.Count; k++)
            pairs.Add((insideAt[boundary[k]][0].Terminal, back[portBase + k].Terminals.Single()));
        SameNodes(pairs, "the block's own wiring");
        return Text(root);
    }

    private static (string Xml, string Instance) BuildReplaced(XElement schematic, List<XElement> originals, List<Element> parsed,
        List<Symbol> symbols, List<Symbol> selected, HashSet<Component> selectedComponents,
        Dictionary<Node, List<(Symbol Symbol, Terminal Terminal)>> insideAt, List<Node> ground, List<Node> boundary,
        HashSet<Node> internalNodes, List<string> names, Func<Node, Coord> pointOf)
    {
        string instanceName = Enumerable.Range(1, 10000).Select(i => "X" + i)
            .First(candidate => !symbols.Any(s => s.Component.Name == candidate));

        // The block as an embedded circuit: copies of the selected components on nodes of its own, a Ground where
        // the selection was grounded, and a Port for each connection to the rest.
        var instance = new LsCircuit { Name = instanceName };
        var innerOf = new Dictionary<Node, Node>();
        int nodeCount = 0;
        Node Inner(Node node)
        {
            if (!innerOf.TryGetValue(node, out Node? inner))
                innerOf[node] = inner = instance.Nodes["_v" + (++nodeCount)];
            return inner;
        }
        foreach (Symbol symbol in selected)
        {
            Component copy = symbol.Component.Clone();
            instance.Components.Add(copy);
            Terminal[] olds = symbol.Terminals.ToArray();
            Terminal[] news = copy.Terminals.ToArray();
            for (int t = 0; t < olds.Length; t++)
                if (olds[t].ConnectedTo != null)
                    news[t].ConnectTo(Inner(olds[t].ConnectedTo));
        }
        foreach (Node node in ground)
        {
            if (insideAt[node].Any(e => e.Symbol.Component is Ground))
                continue;
            var g = new Ground();
            instance.Components.Add(g);
            g.ConnectTo(Inner(node));
        }
        for (int k = 0; k < boundary.Count; k++)
        {
            var port = new Port { Name = names[k], Number = k + 1 };
            instance.Components.Add(port);
            if (port.Name != names[k])
                throw new InputException($"The port name '{names[k]}' clashes with a component name inside the block.");
            port.ConnectTo(Inner(boundary[k]));
        }

        var instanceSymbol = new Symbol(instance);
        List<Terminal> externals = instance.Components.OfType<Port>().Select(p => p.External).ToList();
        List<Symbol> kept = symbols.Where(s => !selectedComponents.Contains(s.Component)).ToList();

        // Where to put the instance: the middle of what it replaces, then nearby places in turn. A candidate is only
        // accepted when the circuit it makes connects every remaining terminal as the original did.
        int midX = (int)Math.Round(selected.Average(s => (double)s.Position.x) / 10.0) * 10;
        int midY = (int)Math.Round(selected.Average(s => (double)s.Position.y) / 10.0) * 10;
        var offsets = new List<(int X, int Y)>();
        for (int dx = -12; dx <= 12; dx++)
            for (int dy = -12; dy <= 12; dy++)
                offsets.Add((dx * 10, dy * 10));
        offsets = offsets.OrderBy(o => Math.Abs(o.X) + Math.Abs(o.Y)).ThenBy(o => o.Y).ThenBy(o => o.X).ToList();

        foreach (var offset in offsets)
        {
            foreach (int variant in new[] { 0, 1 })
            {
                instanceSymbol.Position = new Coord(midX + offset.X, midY + offset.Y);
                var list = new List<XElement>();
                for (int i = 0; i < originals.Count; i++)
                {
                    Element element = parsed[i];
                    if (element is Symbol s && selectedComponents.Contains(s.Component))
                        continue;
                    if (element is Wire w && w.Node != null && internalNodes.Contains(w.Node))
                        continue;
                    list.Add(new XElement(originals[i]));
                }
                list.Add(instanceSymbol.Serialize());
                for (int k = 0; k < boundary.Count; k++)
                {
                    Coord p = pointOf(boundary[k]);
                    Coord q = instanceSymbol.MapTerminal(externals[k]);
                    foreach (Wire wire in Route(p, q, variant))
                        list.Add(wire.Serialize());
                }
                if (Connects(list, kept, boundary, insideAt))
                {
                    var root = new XElement("Schematic", schematic.Attributes().Select(a => new XAttribute(a)), list);
                    return (Text(root), instanceName);
                }
            }
        }
        throw new InputException("A place for the block in the circuit could not be found without joining other wires. Move the components apart and try again.");
    }

    private static IEnumerable<Wire> Route(Coord p, Coord q, int variant)
    {
        if (p.x == q.x && p.y == q.y)
            yield break;
        if (p.x == q.x || p.y == q.y)
        {
            yield return new Wire(p, q);
            yield break;
        }
        Coord bend = variant == 0 ? new Coord(q.x, p.y) : new Coord(p.x, q.y);
        yield return new Wire(p, bend);
        yield return new Wire(bend, q);
    }

    // Does the schematic made of <paramref name="list"/> connect every terminal that stayed as the original did, and
    // every port of the new instance to the node it replaces?
    private static bool Connects(List<XElement> list, List<Symbol> kept, List<Node> boundary,
        Dictionary<Node, List<(Symbol Symbol, Terminal Terminal)>> insideAt)
    {
        List<Element> elements;
        try
        {
            elements = list.Select(Element.Deserialize).ToList();
        }
        catch (Exception)
        {
            return false;
        }
        var check = new Schematic(new NullLog(), elements);
        List<Symbol> now = elements.OfType<Symbol>().ToList();
        if (now.Count != kept.Count + 1)
            return false;
        var pairs = new List<(Terminal Old, Terminal New)>();
        for (int i = 0; i < kept.Count; i++)
        {
            Terminal[] olds = kept[i].Terminals.ToArray();
            Terminal[] news = now[i].Terminals.ToArray();
            if (olds.Length != news.Length)
                return false;
            for (int t = 0; t < olds.Length; t++)
                pairs.Add((olds[t], news[t]));
        }
        Symbol instance = now[kept.Count];
        Terminal[] externals = instance.Terminals.ToArray();
        for (int k = 0; k < boundary.Count; k++)
        {
            // Any terminal outside the selection on that node: the instance's port must be on its new node.
            Terminal outside = boundary[k].Connected.First(t => t.Owner.Tag is Symbol owner && kept.Contains(owner));
            pairs.Add((outside, externals[k]));
        }
        // Every pair must agree, and ports must not meet.
        try
        {
            SameNodes(pairs, "the new circuit");
        }
        catch (InputException)
        {
            return false;
        }
        return true;
    }

    // The pairs of terminals, old and new, must sit on nodes that correspond one to one.
    private static void SameNodes(List<(Terminal Old, Terminal New)> pairs, string what)
    {
        var forward = new Dictionary<Node, Node>();
        var back = new Dictionary<Node, Node>();
        foreach ((Terminal old, Terminal now) in pairs)
        {
            Node? a = old.ConnectedTo;
            Node? b = now.ConnectedTo;
            if ((a == null) != (b == null))
                throw Unclean(what);
            if (a == null || b == null)
                continue;
            if (forward.TryGetValue(a, out Node? f) ? !ReferenceEquals(f, b) : false)
                throw Unclean(what);
            forward[a] = b;
            if (back.TryGetValue(b, out Node? g) ? !ReferenceEquals(g, a) : false)
                throw Unclean(what);
            back[b] = a;
        }
    }

    private static InputException Unclean(string what) =>
        new($"This selection cannot be captured cleanly: {what} would connect things differently from the original. "
            + "Select a different set of components, or check that the wires of the selection end on its terminals.");

    private static string Text(XElement root) => "<?xml version=\"1.0\" encoding=\"utf-8\"?>\n" + root.ToString() + "\n";

    /// <summary>Writes <paramref name="text"/> to <paramref name="path"/>, creating its folder. An existing file is an
    /// <see cref="InputException"/> unless <paramref name="overwrite"/>, and is left as it was. No temporary file stays.</summary>
    public static void Write(string path, string text, bool overwrite)
    {
        string full = Path.GetFullPath(path);
        if (File.Exists(full) && !overwrite)
            throw new InputException($"'{full}' already exists. Use another name, or ask to overwrite it.");
        string folder = Path.GetDirectoryName(full)!;
        Directory.CreateDirectory(folder);
        string temporary = Path.Combine(folder, "." + Path.GetFileName(full) + "." + Guid.NewGuid().ToString("N") + ".tmp");
        try
        {
            File.WriteAllText(temporary, text, new UTF8Encoding(false));
            File.Move(temporary, full, overwrite);
        }
        catch (Exception ex) when (ex is IOException or UnauthorizedAccessException)
        {
            if (File.Exists(temporary))
                File.Delete(temporary);
            throw new InputException($"Can't write '{full}': {ex.Message}", ex);
        }
    }

    /// <summary>The blocks (<c>*.schx</c> files) in <paramref name="library"/>, by name.</summary>
    public static IReadOnlyList<BlockInfo> List(string library)
    {
        var blocks = new List<BlockInfo>();
        if (!Directory.Exists(library))
            return blocks;
        foreach (string file in Directory.EnumerateFiles(library, "*.schx").OrderBy(f => Path.GetFileNameWithoutExtension(f), StringComparer.Ordinal))
        {
            int count;
            try
            {
                SchematicGuard.CheckFile(file);
                using var reader = System.Xml.XmlReader.Create(file, new System.Xml.XmlReaderSettings { DtdProcessing = System.Xml.DtdProcessing.Prohibit, XmlResolver = null });
                count = XDocument.Load(reader).Descendants("Component")
                    .Count(c => c.Attribute("_Type")?.Value.StartsWith("Circuit.Port,", StringComparison.Ordinal) == true);
            }
            catch (Exception ex) when (ex is InputException or System.Xml.XmlException or IOException)
            {
                continue;
            }
            blocks.Add(new BlockInfo(Path.GetFileNameWithoutExtension(file), file, count));
        }
        return blocks;
    }
}
