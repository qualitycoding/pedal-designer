using System.Text.Json.Nodes;
using PedalDesigner.Core;

namespace PedalDesigner.Cli;

/// <summary><c>pd value parse &lt;text&gt; --unit &lt;ohm|F|H|V|A&gt;</c>: reads a component value (RKM or SI) and prints it.</summary>
internal static class ValueCommand
{
    public static int Run(string[] args)
    {
        if (args.Length == 0 || args[0] != "parse")
            throw new UsageException("Usage: pd value parse <text> --unit <ohm|F|H|V|A>");
        var line = new CommandLine(args[1..], new[] { "--unit" });
        line.ExpectPositional(1, "pd value parse <text> --unit <ohm|F|H|V|A>");
        string unitName = line.Required("--unit");
        Circuit.Units unit;
        try
        {
            unit = Values.UnitFromName(unitName);
        }
        catch (ArgumentException ex)
        {
            throw new UsageException(ex.Message);
        }
        ParsedValue parsed = Values.Parse(line.Positional[0], unit);
        return Output.Json(new JsonObject
        {
            ["value"] = parsed.Value,
            ["canonical"] = parsed.Canonical,
            ["unit"] = unitName,
        });
    }
}
