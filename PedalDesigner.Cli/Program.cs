using System.Xml;
using PedalDesigner.Cli;
using PedalDesigner.Core;

Output.Setup();

// Subcommands are registered as their steps add them; one that is not registered exits 2.
var commands = new Dictionary<string, Func<string[], int>>(StringComparer.Ordinal)
{
    ["render"] = RenderCommand.Run,
    ["controls"] = ControlsCommand.Run,
    ["server-op"] = ServerOpCommand.Run,
    ["serve"] = ServeCommand.Run,
};
Registry.AddAll(commands);

try
{
    if (args.Length == 0)
        throw new UsageException("Usage: pd <command> [arguments]. Commands: " + string.Join(", ", commands.Keys.OrderBy(k => k, StringComparer.Ordinal)) + ".");
    if (!commands.TryGetValue(args[0], out var command))
        throw new UsageException($"Unknown command '{args[0]}'. Commands: " + string.Join(", ", commands.Keys.OrderBy(k => k, StringComparer.Ordinal)) + ".");
    return command(args[1..]);
}
catch (UsageException ex)
{
    return Output.Error(Exit.Usage, ex.Message);
}
catch (InputException ex)
{
    return Output.Error(Exit.InvalidInput, ex.Message);
}
catch (XmlException ex)
{
    return Output.Error(Exit.InvalidInput, "The schematic is not well-formed XML: " + ex.Message);
}
catch (SpiceForgeServer.Protocol.ApiException ex)
{
    return Output.Error(Exit.InvalidInput, ex.Message, ex.Code);
}
catch (Exception ex)
{
    return Output.Error(Exit.Internal, ex.Message);
}
