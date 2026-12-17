using System.Text.Json.Nodes;
using System.Xml;
using System.Xml.Linq;
using PedalDesigner.Core;

namespace SpiceForgeServer.Documents;

/// <summary>
/// <c>preflight.run</c>: the pre-flight checks of Pedal Designer (plan/DECISIONS.md D-007) for a document, which is
/// either the editor's own (<c>elements</c>) or schematic text (<c>schx</c>, as a file holds it). The existing build
/// check comes from <see cref="CircuitChecker"/>; the rest is <see cref="Preflight"/>, in Core.
/// </summary>
public static class PreflightService
{
    /// <summary>With <paramref name="bench"/> the cost checks of D-008 run too, unless a simulation is playing.</summary>
    public static JsonObject Run(JsonObject document, bool bench = true, bool simulationPlaying = false)
    {
        JsonObject elementsDocument = document;
        if (document["schx"] is JsonValue value && value.TryGetValue(out string? text))
        {
            try
            {
                elementsDocument = SchxConverter.ToDocument(ParseSchx(text), SchxConverter.ResolveComponent);
            }
            catch (FormatException ex)
            {
                throw new InputException("The schematic could not be read: " + ex.Message, ex);
            }
        }

        JsonObject check = CircuitChecker.Check(elementsDocument);
        XElement schematic = SchxConverter.ToSchematic(elementsDocument);
        JsonArray elements = elementsDocument["elements"] as JsonArray ?? new JsonArray();
        var ids = new List<string>();
        for (int i = 0; i < elements.Count; i++)
            ids.Add(elements[i] is JsonObject e && e["id"] is JsonValue v && v.TryGetValue(out string? id) ? id : $"#{i}");
        PreflightResult result = Preflight.Run(schematic, check, ids);
        if (bench)
            result = PreflightBench.Apply(result, schematic, simulationPlaying);
        return result.ToJson();
    }

    /// <summary>The schematic root element of a document: its <c>schx</c> text, checked as every schematic file is, or the
    /// editor's <c>elements</c>.</summary>
    public static XElement RootOf(JsonObject document) =>
        document["schx"] is JsonValue value && value.TryGetValue(out string? text) ? ParseSchx(text) : SchxConverter.ToSchematic(document);

    private static XElement ParseSchx(string text)
    {
        SchematicGuard.CheckText(text);
        try
        {
            using var reader = XmlReader.Create(new StringReader(text), new XmlReaderSettings { DtdProcessing = DtdProcessing.Prohibit, XmlResolver = null });
            return XDocument.Load(reader).Root ?? throw new InputException("The schematic has no root element.");
        }
        catch (XmlException ex)
        {
            throw new InputException("The schematic is not well-formed XML: " + ex.Message, ex);
        }
    }
}
