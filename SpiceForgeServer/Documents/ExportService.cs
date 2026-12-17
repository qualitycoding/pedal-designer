using System.Collections.Concurrent;
using System.Security.Cryptography;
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
    // Folders `export.emit` wrote in this server session, with the SHA-256 of their src/Engine.cpp (D-008 "Server-side builds").
    private static readonly ConcurrentDictionary<string, string> Emitted = new(OperatingSystem.IsWindows() ? StringComparer.OrdinalIgnoreCase : StringComparer.Ordinal);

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
            JsonObject manifest = Exporter.Emit(new ExportRequest(temp, output, name));
            if (manifest["engine_sha256"]?.GetValue<string>() is string hash)
                Emitted[Path.GetFullPath(output)] = hash;
            return manifest;
        }
        finally
        {
            try { File.Delete(temp); } catch (IOException) { }
        }
    }

    /// <summary>
    /// <c>export.build</c>: builds the VST3 of a folder that <c>export.emit</c> wrote in this server session and whose
    /// <c>src/Engine.cpp</c> still has the hash recorded then. It runs on its own thread, so other requests are served meanwhile,
    /// and sends an <c>export.progress</c> event ({dir, message}) to the requesting session for each step; the response is
    /// <c>pd export build</c>'s result.
    /// </summary>
    public static async Task<JsonNode?> Build(Hub hub, Session session, Args args)
    {
        string dir = Path.GetFullPath(args.String("dir"));
        string? iplug2 = args.OptionalString("iplug2");
        if (!Emitted.TryGetValue(dir, out string? recorded))
            throw new ApiException(ErrorCodes.BadRequest, $"'{dir}' was not written by export.emit in this session, so it will not be built.");
        string engineFile = Path.Combine(dir, "src", "Engine.cpp");
        if (!File.Exists(engineFile) || !string.Equals(Convert.ToHexString(SHA256.HashData(File.ReadAllBytes(engineFile))), recorded, StringComparison.OrdinalIgnoreCase))
            throw new ApiException(ErrorCodes.BadRequest, "src/Engine.cpp changed after export.emit wrote it, so the folder will not be built.");

        void Progress(string message) =>
            hub.Broadcast("export.progress", new JsonObject { ["dir"] = dir, ["message"] = message }, s => ReferenceEquals(s, session));

        try
        {
            return await Task.Run<JsonNode?>(() => ExportBuilder.Build(dir, iplug2, Progress));
        }
        catch (ToolchainMissingException ex)
        {
            var missing = new JsonArray(ex.Missing.Select(m => (JsonNode?)JsonValue.Create(m)).ToArray());
            throw new ApiException(ErrorCodes.Unsupported, ex.Message, new JsonObject { ["error"] = "toolchain-missing", ["missing"] = missing });
        }
        catch (InputException ex)
        {
            throw new ApiException(ErrorCodes.BadRequest, ex.Message);
        }
        catch (InvalidOperationException ex)
        {
            // A failed cmake step or a missing bundle: its message (the tail of cmake's output), not a stack trace, goes to the dialog.
            throw new ApiException(ErrorCodes.IoError, ex.Message);
        }
    }
}
