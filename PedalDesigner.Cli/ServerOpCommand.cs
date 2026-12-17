using System.Text.Json;
using System.Text.Json.Nodes;
using Microsoft.Extensions.Configuration;
using PedalDesigner.Core;
using SpiceForgeServer;
using SpiceForgeServer.Protocol;

namespace PedalDesigner.Cli;

/// <summary>
/// <c>pd server-op &lt;op&gt; --args &lt;json&gt;</c>: one operation of the editor server's own dispatcher
/// (<see cref="Api"/>), run without a socket. The server context is built with the internal clock for audio and no
/// editor window, so nothing touches an audio device.
/// </summary>
internal static class ServerOpCommand
{
    public static int Run(string[] args)
    {
        var line = new CommandLine(args, new[] { "--args" });
        line.ExpectPositional(1, "pd server-op <op> --args <json>");
        string op = line.Positional[0];
        JsonObject arguments;
        try
        {
            arguments = JsonNode.Parse(line.Value("--args") ?? "{}") as JsonObject
                ?? throw new InputException("--args must be a JSON object.");
        }
        catch (JsonException ex)
        {
            throw new InputException("--args is not valid JSON: " + ex.Message, ex);
        }

        var configuration = new ConfigurationBuilder()
            .AddInMemoryCollection(new Dictionary<string, string?> { ["audio"] = "None", ["open"] = "none" })
            .Build();
        ServerOptions options = ServerOptions.From(configuration);
        using var context = new ServerContext(options);
        var api = new Api(context);
        var session = new Session(null) { Greeted = true };
        JsonNode? result = api.Handle(session, op, new Args(arguments)).GetAwaiter().GetResult();
        return Output.Json(result ?? new JsonObject());
    }
}
