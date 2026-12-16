using System.Globalization;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using PedalDesigner.Core;

namespace PedalDesigner.Export;

/// <summary>What <c>pd export emit</c> is asked for.</summary>
public sealed record ExportRequest(string SchematicPath, string OutputDirectory, string Name, int Oversample = 8);

/// <summary>
/// <c>pd export emit</c> (plan/DECISIONS.md D-003, D-004, D-008): checks the name and the output folder, builds the engine, and
/// writes the C++ project and its manifest. Nothing is written until everything that can be refused has been, and nothing
/// is written outside the output folder.
/// </summary>
public static class Exporter
{
    public const int Oversample = 8;
    public const int IterationCap = 8;
    public static readonly IReadOnlyList<int> Rates = new[] { 44100, 48000, 88200, 96000 };

    public const string SpiceForgeCommit = "73b0f3f04f512b176db4f7f6ab7d9587c00e26bd";
    public const string IPlug2Commit = "533d99def597952eb046becd70c86adc34090ff2";
    public const string Vst3SdkTag = "v3.8.1_build_84";

    private static readonly UTF8Encoding Utf8 = new(false);

    public static JsonObject Emit(ExportRequest request)
    {
        NameRules.Check(request.Name, "Plug-in name");
        if (request.Oversample != Oversample)
            throw new InputException($"The export always uses {Oversample}x oversampling, not {request.Oversample}.");
        string outputDirectory = Path.GetFullPath(request.OutputDirectory);
        if (File.Exists(outputDirectory))
            throw new InputException($"'{outputDirectory}' is a file; --out must name a folder.");
        if (Directory.Exists(outputDirectory) && Directory.EnumerateFileSystemEntries(outputDirectory).Any())
            throw new InputException($"'{outputDirectory}' already holds files; --out must be empty or new.");

        SchematicGuard.CheckFile(request.SchematicPath);
        SchematicGuard.CheckPotPositions(request.SchematicPath);
        ControlList controls = Controls.List(request.SchematicPath);
        var parameters = new List<ExportParameter>();
        foreach (PotInfo pot in controls.Pots)
        {
            // A saved position of NaN, infinity or outside 0..1 would become the plug-in's default and reach the engine as it is.
            if (!double.IsFinite(pot.Position) || pot.Position < 0 || pot.Position > 1)
                throw new InputException($"Pot '{pot.Name}' is set to {pot.Position.ToString(System.Globalization.CultureInfo.InvariantCulture)}; a pot's position must be a number from 0 to 1.");
        }
        foreach (PotInfo pot in controls.Pots)
            parameters.Add(new ExportParameter(parameters.Count, pot.Name, "pot", pot.Position, 0));
        foreach (SwitchInfo sw in controls.Switches)
            parameters.Add(new ExportParameter(parameters.Count, sw.Name, "switch",
                sw.Positions > 1 ? (double)sw.Position / (sw.Positions - 1) : 0.0, Math.Max(sw.Positions - 1, 1)));

        // The control names go into C++ source through LiteralWriter, which refuses what it cannot carry.
        foreach (ExportParameter p in parameters)
            LiteralWriter.Quote(p.Name, "Control name");

        EmittedEngine engine = EngineEmitter.Emit(request.SchematicPath, Rates, Oversample, IterationCap);
        string engineSource = engine.Source.Replace("\r\n", "\n");

        string pluginId = PluginIdentity.PluginId(request.Name, parameters);
        string code = PluginIdentity.FourCharacterCode(pluginId);
        var manifest = new JsonObject
        {
            ["name"] = request.Name,
            ["plugin_id"] = pluginId,
            ["oversample"] = Oversample,
            ["iteration_cap"] = IterationCap,
            ["resampling"] = "linear",
            ["rates"] = new JsonArray(Rates.Select(r => (JsonNode?)JsonValue.Create(r)).ToArray()),
            ["parameters"] = new JsonArray(parameters.Select(p => (JsonNode?)new JsonObject
            {
                ["id"] = p.Id,
                ["name"] = p.Name,
                ["kind"] = p.Kind,
                ["default"] = p.Default,
                ["steps"] = p.Steps,
            }).ToArray()),
            ["engine_sha256"] = Convert.ToHexString(SHA256.HashData(Utf8.GetBytes(engineSource))).ToLowerInvariant(),
            ["spiceforge_commit"] = SpiceForgeCommit,
            ["iplug2_commit"] = IPlug2Commit,
            ["vst3_sdk_tag"] = Vst3SdkTag,
        };

        Dictionary<string, string> files = ProjectFiles.Build(request.Name, code, parameters, engine.Header.Replace("\r\n", "\n"), engineSource);
        files["export.json"] = manifest.ToJsonString(new System.Text.Json.JsonSerializerOptions { WriteIndented = true, Encoder = System.Text.Encodings.Web.JavaScriptEncoder.UnsafeRelaxedJsonEscaping }) + "\n";
        Write(outputDirectory, files);
        return manifest;
    }

    private static void Write(string outputDirectory, Dictionary<string, string> files)
    {
        bool created = !Directory.Exists(outputDirectory);
        var written = new List<string>();
        try
        {
            foreach ((string relative, string text) in files.OrderBy(f => f.Key, StringComparer.Ordinal))
            {
                string path = Path.GetFullPath(Path.Combine(outputDirectory, relative));
                if (!path.StartsWith(outputDirectory + Path.DirectorySeparatorChar, StringComparison.Ordinal))
                    throw new InvalidOperationException($"'{relative}' would be written outside the output folder.");
                Directory.CreateDirectory(Path.GetDirectoryName(path)!);
                File.WriteAllBytes(path, Utf8.GetBytes(text));
                written.Add(path);
            }
        }
        catch
        {
            foreach (string path in written)
                try { File.Delete(path); } catch (IOException) { }
            if (created)
                try { Directory.Delete(outputDirectory, true); } catch (IOException) { }
            throw;
        }
    }
}
