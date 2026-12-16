using PedalDesigner.Core;
using PedalDesigner.Export;

namespace PedalDesigner.Cli;

/// <summary><c>pd export emit &lt;schematic&gt; --out &lt;dir&gt; --name &lt;PluginName&gt; [--oversample N]</c>: writes the C++
/// project of a design (plan/DECISIONS.md D-008). <c>export build</c> comes with S-010.</summary>
internal static class ExportCommand
{
    private const string Usage = "pd export emit <schematic> --out <dir> --name <PluginName> [--oversample N]";

    public static int Run(string[] args)
    {
        if (args.Length == 0 || args[0] != "emit")
            throw new UsageException("Usage: " + Usage);
        var line = new CommandLine(args[1..], new[] { "--out", "--name", "--oversample" });
        line.ExpectPositional(1, Usage);
        var request = new ExportRequest(line.Positional[0], line.Required("--out"), line.Required("--name"), line.Int("--oversample", Exporter.Oversample));
        return Output.Json(Exporter.Emit(request));
    }
}
