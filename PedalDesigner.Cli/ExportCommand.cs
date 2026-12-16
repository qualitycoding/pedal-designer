using System.Text.Json.Nodes;
using PedalDesigner.Core;
using PedalDesigner.Export;

namespace PedalDesigner.Cli;

/// <summary><c>pd export emit &lt;schematic&gt; --out &lt;dir&gt; --name &lt;PluginName&gt; [--oversample N]</c>: writes the C++
/// project of a design (plan/DECISIONS.md D-008). <c>export build</c> builds its VST3 bundle (S-010).</summary>
internal static class ExportCommand
{
    private const string Usage = "pd export emit <schematic> --out <dir> --name <PluginName> [--oversample N]";
    private const string BuildUsage = "pd export build <dir> [--iplug2 <path>]";

    public static int Run(string[] args)
    {
        if (args.Length > 0 && args[0] == "build")
            return Build(args[1..]);
        if (args.Length == 0 || args[0] != "emit")
            throw new UsageException($"Usage: {Usage}; {BuildUsage}");
        var line = new CommandLine(args[1..], new[] { "--out", "--name", "--oversample" });
        line.ExpectPositional(1, Usage);
        var request = new ExportRequest(line.Positional[0], line.Required("--out"), line.Required("--name"), line.Int("--oversample", Exporter.Oversample));
        return Output.Json(Exporter.Emit(request));
    }

    private static int Build(string[] args)
    {
        var line = new CommandLine(args, new[] { "--iplug2" });
        line.ExpectPositional(1, BuildUsage);
        try
        {
            return Output.Json(ExportBuilder.Build(line.Positional[0], line.Value("--iplug2"), message => Console.Error.WriteLine(message)));
        }
        catch (ToolchainMissingException ex)
        {
            return Output.Json(new JsonObject
            {
                ["error"] = "toolchain-missing",
                ["missing"] = new JsonArray(ex.Missing.Select(m => (JsonNode?)JsonValue.Create(m)).ToArray()),
                ["message"] = ex.Message,
            }, Exit.ToolchainMissing);
        }
    }
}
