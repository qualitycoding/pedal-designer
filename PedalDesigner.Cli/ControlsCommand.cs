using System.Text.Json.Nodes;
using PedalDesigner.Core;

namespace PedalDesigner.Cli;

/// <summary><c>pd controls &lt;schematic&gt;</c>: the pots and switches, as the engine names them.</summary>
internal static class ControlsCommand
{
    public static int Run(string[] args)
    {
        var line = new CommandLine(args, Array.Empty<string>());
        line.ExpectPositional(1, "pd controls <schematic>");
        ControlList list = Controls.List(line.Positional[0]);
        var pots = new JsonArray();
        foreach (PotInfo p in list.Pots)
            pots.Add(new JsonObject { ["name"] = p.Name, ["position"] = p.Position, ["sweep"] = p.Sweep });
        var switches = new JsonArray();
        foreach (SwitchInfo s in list.Switches)
            switches.Add(new JsonObject { ["name"] = s.Name, ["positions"] = s.Positions, ["position"] = s.Position });
        return Output.Json(new JsonObject { ["pots"] = pots, ["switches"] = switches });
    }
}
