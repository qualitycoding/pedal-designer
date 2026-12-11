using System.Text.Json.Nodes;
using PedalDesigner.Core;
using SpiceForgeServer.Documents;

namespace PedalDesigner.Cli;

/// <summary><c>pd preflight &lt;schematic&gt;</c>: the pre-flight checks, as JSON with <c>errors</c> and <c>warnings</c>.
/// Findings are the result (exit 0); a file that is not a schematic is an input error (exit 4).</summary>
internal static class PreflightCommand
{
    public static int Run(string[] args)
    {
        var line = new CommandLine(args, Array.Empty<string>());
        line.ExpectPositional(1, "pd preflight <schematic>");
        string path = line.Positional[0];
        SchematicGuard.CheckFile(path);
        string text;
        try
        {
            text = File.ReadAllText(path);
        }
        catch (Exception ex) when (ex is IOException or UnauthorizedAccessException)
        {
            throw new InputException($"Can't read '{path}': {ex.Message}", ex);
        }
        return Output.Json(PreflightService.Run(new JsonObject { ["schx"] = text }));
    }
}
