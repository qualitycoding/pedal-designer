using System.Xml;

namespace PedalDesigner.Core;

/// <summary>
/// The one check every command makes of a schematic file before anything deserialises it (plan/DECISIONS.md D-007,
/// T-042, T-043). A pre-pass with an <see cref="XmlReader"/> that prohibits DTDs and has no resolver (so no external
/// entity is ever read and no entity expands), which
/// <list type="bullet">
/// <item>refuses a file that is not well-formed XML;</item>
/// <item>refuses any <c>Type</c> attribute of an <c>Element</c>, and any <c>_Type</c> attribute, whose type name does not
/// resolve, by name lookup in the Circuit and ComputerAlgebra assemblies only, to a type assignable to
/// <see cref="Circuit.Element"/> or <see cref="Circuit.Component"/>;</item>
/// <item>refuses embedded circuits nested deeper than <see cref="MaxCircuitDepth"/>, and elements nested deeper than
/// <see cref="MaxElementDepth"/>.</item>
/// </list>
/// Everything it refuses is an <see cref="InputException"/>.
/// </summary>
public static class SchematicGuard
{
    /// <summary>The deepest nesting of embedded circuits (<c>Circuit.Circuit</c> components) that is accepted.</summary>
    public const int MaxCircuitDepth = 64;

    /// <summary>The deepest nesting of XML elements that is accepted. A real schematic nests a few levels per embedded circuit
    /// (at most <see cref="MaxCircuitDepth"/> of them); a file nested far deeper would overflow the stack of the recursive
    /// readers downstream, which no handler can catch.</summary>
    public const int MaxElementDepth = 1000;

    private static readonly System.Reflection.Assembly[] Assemblies =
    {
        typeof(Circuit.Element).Assembly,
        typeof(ComputerAlgebra.Expression).Assembly,
    };

    /// <summary>Checks the file at <paramref name="path"/>.</summary>
    public static void CheckFile(string path)
    {
        using Stream stream = OpenRead(path);
        Check(stream, path);
    }

    /// <summary>Checks schematic text held in memory (a document the editor sent).</summary>
    /// <summary>
    /// Refuses a pot whose saved position (the <c>Wipe</c> attribute) is NaN, infinite or outside 0..1, before the schematic is
    /// solved: LiveSPICE reads a plain number without a check, and the position becomes the plug-in's default control value.
    /// </summary>
    public static void CheckPotPositions(string path)
    {
        using XmlReader reader = XmlReader.Create(path, Settings());
        while (reader.Read())
        {
            if (reader.NodeType != XmlNodeType.Element || reader.GetAttribute("Wipe") is not string text)
                continue;
            string name = reader.GetAttribute("Name") ?? "a pot";
            if (!double.TryParse(text, System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out double wipe)
                || !double.IsFinite(wipe) || wipe < 0 || wipe > 1)
                throw new InputException($"Pot '{name}' is set to '{text}'; a pot's position must be a number from 0 to 1.");
        }
    }

    public static void CheckText(string text, string label = "the schematic")
    {
        using var reader = new StringReader(text);
        Check(reader, label);
    }

    private static Stream OpenRead(string path)
    {
        try
        {
            return File.OpenRead(path);
        }
        catch (Exception ex) when (ex is IOException or UnauthorizedAccessException or ArgumentException or NotSupportedException)
        {
            throw new InputException($"Can't read '{path}': {ex.Message}", ex);
        }
    }

    private static XmlReaderSettings Settings() => new()
    {
        DtdProcessing = DtdProcessing.Prohibit,
        XmlResolver = null,
        // Even without a DTD an attacker can make a huge document; the limits are generous for real schematics.
        MaxCharactersInDocument = 256L * 1024 * 1024,
        IgnoreComments = true,
        IgnoreProcessingInstructions = true,
    };

    private static void Check(Stream stream, string label)
    {
        using XmlReader reader = XmlReader.Create(stream, Settings());
        Walk(reader, label);
    }

    private static void Check(TextReader text, string label)
    {
        using XmlReader reader = XmlReader.Create(text, Settings());
        Walk(reader, label);
    }

    private static void Walk(XmlReader reader, string label)
    {
        try
        {
            // The depth of circuits inside circuits: a stack of "is this open element an embedded circuit".
            var open = new Stack<bool>();
            int circuits = 0;
            bool sawRoot = false;
            while (reader.Read())
            {
                if (reader.NodeType == XmlNodeType.Element)
                {
                    if (reader.Depth > MaxElementDepth)
                        throw new InputException($"{label} nests elements deeper than {MaxElementDepth} levels.");
                    if (!sawRoot)
                    {
                        sawRoot = true;
                        if (reader.LocalName != "Schematic")
                            throw new InputException($"{label} is not a schematic: its root element is '{reader.LocalName}', not 'Schematic'.");
                    }
                    bool isCircuit = false;
                    string? type = reader.GetAttribute("_Type");
                    if (type != null)
                    {
                        CheckTypeName(type, label);
                        isCircuit = type.StartsWith("Circuit.Circuit,", StringComparison.Ordinal);
                    }
                    if (reader.LocalName == "Element" && reader.GetAttribute("Type") is string elementType)
                        CheckTypeName(elementType, label);
                    if (isCircuit && ++circuits > MaxCircuitDepth)
                        throw new InputException($"{label} nests circuits deeper than {MaxCircuitDepth} levels.");
                    if (!reader.IsEmptyElement)
                        open.Push(isCircuit);
                }
                else if (reader.NodeType == XmlNodeType.EndElement)
                {
                    if (open.Count > 0 && open.Pop())
                        circuits--;
                }
            }
            if (!sawRoot)
                throw new InputException($"{label} is empty.");
        }
        catch (XmlException ex)
        {
            throw new InputException($"{label} is not well-formed XML: {ex.Message}", ex);
        }
    }

    /// <summary>
    /// A type name as a schematic file stores it: "Circuit.Resistor, Circuit, Version=1.0.0.0, Culture=neutral,
    /// PublicKeyToken=null". Resolved by looking the first part up in the two assemblies, never through
    /// <see cref="Type.GetType(string)"/>, which would search every loaded assembly.
    /// </summary>
    private static void CheckTypeName(string name, string label)
    {
        string[] parts = name.Split(',', 3, StringSplitOptions.TrimEntries);
        if (parts.Length < 2 || parts[0].Length == 0)
            throw new InputException($"{label} names a type in a form that isn't recognised: '{Truncate(name)}'.");
        Type? type = null;
        foreach (var assembly in Assemblies)
        {
            if (!string.Equals(assembly.GetName().Name, parts[1], StringComparison.Ordinal))
                continue;
            type = assembly.GetType(parts[0], throwOnError: false, ignoreCase: false);
            break;
        }
        if (type == null || !(typeof(Circuit.Element).IsAssignableFrom(type) || typeof(Circuit.Component).IsAssignableFrom(type)))
            throw new InputException($"{label} names a type that isn't a schematic element or component: '{Truncate(parts[0])}'.");
    }

    private static string Truncate(string text) => text.Length <= 80 ? text : text[..80] + "...";
}
