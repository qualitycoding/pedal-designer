using System.Text.Json.Nodes;
using System.Xml;
using System.Xml.Linq;
using PedalDesigner.Core;

namespace PedalDesigner.Cli;

/// <summary>
/// <c>pd block capture &lt;schematic&gt; --select R2,C2 --name Tone --out &lt;library&gt; [--replace-out &lt;file&gt;] [--overwrite]
/// [--ports A,B]</c>: makes a block of the selected components (plan/DECISIONS.md D-006). Nothing is written unless the
/// whole capture succeeds, and an existing file is refused unless <c>--overwrite</c>.
/// </summary>
internal static class BlockCommand
{
    public static int Run(string[] args)
    {
        if (args.Length == 0 || args[0] != "capture")
            throw new UsageException("Usage: pd block capture <schematic> --select <names> --name <block> --out <library folder> [--replace-out <file>] [--overwrite] [--ports <names>]");
        var line = new CommandLine(args[1..], new[] { "--select", "--name", "--out", "--replace-out", "--ports" }, new[] { "--overwrite" });
        line.ExpectPositional(1, "pd block capture <schematic> --select <names> --name <block> --out <library folder>");
        string path = line.Positional[0];
        string[] select = line.Required("--select").Split(',', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries);
        string name = line.Required("--name");
        string library = line.Required("--out");
        string? replaceOut = line.Value("--replace-out");
        bool overwrite = line.Flag("--overwrite");
        string[]? ports = line.Value("--ports")?.Split(',', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries);

        SchematicGuard.CheckFile(path);
        XElement root;
        try
        {
            using var reader = XmlReader.Create(path, new XmlReaderSettings { DtdProcessing = DtdProcessing.Prohibit, XmlResolver = null });
            root = XDocument.Load(reader).Root ?? throw new InputException("The schematic has no root element.");
        }
        catch (Exception ex) when (ex is XmlException or IOException)
        {
            throw new InputException($"Can't read '{path}': {ex.Message}", ex);
        }

        CaptureResult result = Blocks.Capture(root, select, name, replaceOut != null, ports);
        string blockPath = Path.Combine(library, name + ".schx");
        // Refuse before writing anything, so that a refusal leaves no half result.
        if (File.Exists(blockPath) && !overwrite)
            throw new InputException($"'{Path.GetFullPath(blockPath)}' already exists. Use another name, or --overwrite.");
        if (replaceOut != null && File.Exists(replaceOut) && !overwrite)
            throw new InputException($"'{Path.GetFullPath(replaceOut)}' already exists. Use another file, or --overwrite.");
        Blocks.Write(blockPath, result.BlockXml, overwrite);
        if (replaceOut != null)
            Blocks.Write(replaceOut, result.ReplacedXml!, overwrite);

        var portArray = new JsonArray();
        foreach (BlockPort port in result.Ports)
            portArray.Add(new JsonObject { ["name"] = port.Name, ["x"] = port.X, ["y"] = port.Y });
        var output = new JsonObject { ["name"] = result.Name, ["path"] = Path.GetFullPath(blockPath), ["ports"] = portArray };
        if (replaceOut != null)
        {
            output["replaced"] = Path.GetFullPath(replaceOut);
            output["instance"] = result.Instance;
        }
        return Output.Json(output);
    }
}
