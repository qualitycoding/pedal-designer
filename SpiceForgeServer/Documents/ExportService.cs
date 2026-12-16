using System.Text.Json.Nodes;
using System.Xml.Linq;
using PedalDesigner.Core;
using PedalDesigner.Export;
using SpiceForgeServer.Protocol;

namespace SpiceForgeServer.Documents;

/// <summary>
/// <c>export.emit</c> and <c>export.engineSettings</c> (plan/DECISIONS.md D-003, D-008). The export always uses the fixed
/// engine settings; <c>export.engineSettings</c> reports them beside what the editor's preview runs at, so that the export
/// dialog can show both (the dialog itself is S-012's).
/// </summary>
public static class ExportService
{
    private static JsonObject FixedSettings() => new()
    {
        ["oversample"] = Exporter.Oversample,
        ["iteration_cap"] = Exporter.IterationCap,
        ["resampling"] = "linear",
    };

    /// <summary>The settings the preview runs at: the persisted <c>simulationDefaults</c> of the server's settings.</summary>
    public static JsonObject EngineSettings(ServerOptions options, JsonObject defaults) => new()
    {
        ["preview"] = new JsonObject
        {
            ["oversample"] = defaults["oversample"]?.GetValue<int>() ?? Exporter.Oversample,
            ["iteration_cap"] = defaults["iterationCap"]?.GetValue<int>() ?? Exporter.IterationCap,
            ["resampling"] = defaults["resampling"]?.GetValue<string>() ?? "linear",
        },
        ["export"] = FixedSettings(),
    };

    public static JsonObject Emit(Args args)
    {
        string name = args.String("name");
        string output = args.String("out");
        XElement root = PreflightService.RootOf(args.Object("document"));
        string temp = Path.Combine(Path.GetTempPath(), "pd-export-" + Guid.NewGuid().ToString("N") + ".schx");
        try
        {
            new XDocument(root).Save(temp);
            return Exporter.Emit(new ExportRequest(temp, output, name));
        }
        finally
        {
            try { File.Delete(temp); } catch (IOException) { }
        }
    }
}
