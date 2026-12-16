namespace PedalDesigner.Cli;

/// <summary>Where later steps register their subcommands (value, preflight, block, export, bench), so Program.cs stays short.</summary>
internal static class Registry
{
    public static void AddAll(Dictionary<string, Func<string[], int>> commands)
    {
        commands["value"] = ValueCommand.Run;
        commands["preflight"] = PreflightCommand.Run;
        commands["block"] = BlockCommand.Run;
        commands["export"] = ExportCommand.Run;
        commands["bench"] = BenchCommand.Run;
    }
}
