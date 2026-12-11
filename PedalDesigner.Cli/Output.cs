using System.Text;
using System.Text.Json;
using System.Text.Json.Nodes;

namespace PedalDesigner.Cli;

/// <summary>Exit codes of plan/DECISIONS.md, Interfaces. Never 3: that is the stub's "not implemented".</summary>
internal static class Exit
{
    public const int Ok = 0;
    public const int Usage = 2;
    public const int InvalidInput = 4;
    public const int ToolchainMissing = 5;
    public const int Internal = 6;
}

/// <summary>A command line that is wrong (exit 2).</summary>
internal sealed class UsageException : Exception
{
    public UsageException(string message) : base(message) { }
}

/// <summary>Every command writes one JSON object to standard output.</summary>
internal static class Output
{
    private static readonly JsonSerializerOptions Options = new() { WriteIndented = false, Encoder = System.Text.Encodings.Web.JavaScriptEncoder.UnsafeRelaxedJsonEscaping };

    public static void Setup()
    {
        Console.OutputEncoding = new UTF8Encoding(false);
    }

    public static int Json(JsonNode node, int exitCode = Exit.Ok)
    {
        Console.Out.WriteLine(node.ToJsonString(Options));
        Console.Out.Flush();
        return exitCode;
    }

    public static int Error(int exitCode, string message, string? code = null)
    {
        var o = new JsonObject { ["error"] = message };
        if (code != null)
            o["code"] = code;
        return Json(o, exitCode);
    }
}
