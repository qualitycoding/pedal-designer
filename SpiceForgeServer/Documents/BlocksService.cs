using System.Text.Json.Nodes;
using PedalDesigner.Core;
using SpiceForgeServer.Protocol;

namespace SpiceForgeServer.Documents;

/// <summary>
/// <c>blocks.capture</c> and <c>blocks.list</c>: Pedal Designer's block library (plan/DECISIONS.md D-006). The library
/// folder is the <c>blocks</c> folder beside the server's settings file unless the call gives <c>library</c>.
/// </summary>
public static class BlocksService
{
    /// <summary>The default library: <c>blocks</c> inside the folder that holds the settings file.</summary>
    public static string DefaultLibrary(ServerOptions options) =>
        Path.Combine(Path.GetDirectoryName(Path.GetFullPath(options.SettingsPath)) ?? ".", "blocks");

    public static JsonObject Capture(ServerOptions options, Args args)
    {
        string library = args.OptionalString("library") ?? DefaultLibrary(options);
        string name = args.String("name");
        bool overwrite = args.Bool("overwrite", false);
        bool replace = args.Bool("replace", false);
        var select = args.Array("select").Select(n => n?.GetValue<string>() ?? "").ToList();
        List<string>? ports = args.OptionalArray("ports")?.Select(n => n?.GetValue<string>() ?? "").ToList();

        CaptureResult result = Blocks.Capture(PreflightService.RootOf(args.Object("document")), select, name, replace, ports);
        string blockPath = Path.Combine(library, name + ".schx");
        if (File.Exists(blockPath) && !overwrite)
            throw new InputException($"'{Path.GetFullPath(blockPath)}' already exists. Use another name, or overwrite it.");
        Blocks.Write(blockPath, result.BlockXml, overwrite);

        var portArray = new JsonArray();
        foreach (BlockPort port in result.Ports)
            portArray.Add(new JsonObject { ["name"] = port.Name, ["x"] = port.X, ["y"] = port.Y });
        var output = new JsonObject { ["name"] = result.Name, ["path"] = Path.GetFullPath(blockPath), ["ports"] = portArray };
        if (replace)
        {
            output["replacedSchx"] = result.ReplacedXml;
            output["instance"] = result.Instance;
        }
        return output;
    }

    public static JsonObject List(ServerOptions options, Args args)
    {
        string library = args.OptionalString("library") ?? DefaultLibrary(options);
        var blocks = new JsonArray();
        foreach (BlockInfo block in Blocks.List(library))
            blocks.Add(new JsonObject { ["name"] = block.Name, ["path"] = Path.GetFullPath(block.Path), ["ports"] = block.Ports });
        return new JsonObject { ["library"] = Path.GetFullPath(library), ["blocks"] = blocks };
    }
}
