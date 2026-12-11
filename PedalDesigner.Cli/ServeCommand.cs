using System.Diagnostics;
using System.Runtime.InteropServices;
using PedalDesigner.Core;
using SpiceForgeServer;

namespace PedalDesigner.Cli;

/// <summary>
/// <c>pd serve --port &lt;p&gt;</c>: starts the editor server on 127.0.0.1:p with no browser and no audio device and
/// prints one line, <c>URL: &lt;url with token&gt;</c>, once it is listening. It runs until terminated. The server
/// runs as a child process (as SpiceForge.Validate starts it), which this command stops when it ends.
/// </summary>
internal static class ServeCommand
{
    public static int Run(string[] args)
    {
        var line = new CommandLine(args, new[] { "--port" });
        line.ExpectPositional(0, "pd serve --port <p>");
        int port = line.Int("--port", 0);
        if (port < 1 || port > 65535)
            throw new UsageException("--port <p> is required and must be from 1 to 65535.");

        string serverDll = Path.Combine(AppContext.BaseDirectory, "SpiceForgeServer.dll");
        if (!File.Exists(serverDll))
            throw new InvalidOperationException($"SpiceForgeServer.dll is not beside pd.dll ({AppContext.BaseDirectory}).");
        string host = Environment.ProcessPath ?? "dotnet";
        string token = ServerOptions.NewToken();

        var start = new ProcessStartInfo(host)
        {
            RedirectStandardOutput = true,
            RedirectStandardError = true,
            UseShellExecute = false,
        };
        start.ArgumentList.Add(serverDll);
        foreach (string a in new[] { "--port", port.ToString(System.Globalization.CultureInfo.InvariantCulture), "--token", token, "--open", "none", "--audio", "None" })
            start.ArgumentList.Add(a);

        using Process server = Process.Start(start) ?? throw new InvalidOperationException("The server did not start.");
        var listening = new TaskCompletionSource(TaskCreationOptions.RunContinuationsAsynchronously);
        server.OutputDataReceived += (_, e) =>
        {
            if (e.Data != null && e.Data.Contains("listening on ws://", StringComparison.Ordinal))
                listening.TrySetResult();
        };
        server.ErrorDataReceived += (_, e) =>
        {
            if (e.Data != null)
                Console.Error.WriteLine(e.Data);
        };
        server.BeginOutputReadLine();
        server.BeginErrorReadLine();

        var stop = new TaskCompletionSource(TaskCreationOptions.RunContinuationsAsynchronously);
        using var term = PosixSignalRegistration.Create(PosixSignal.SIGTERM, ctx => { ctx.Cancel = true; stop.TrySetResult(); });
        using var intr = PosixSignalRegistration.Create(PosixSignal.SIGINT, ctx => { ctx.Cancel = true; stop.TrySetResult(); });
        _ = server.WaitForExitAsync().ContinueWith(_ => stop.TrySetResult());
        try
        {
            if (!Task.WaitAny(new Task[] { listening.Task, stop.Task }, TimeSpan.FromSeconds(90)).Equals(0))
                throw new InvalidOperationException(server.HasExited
                    ? $"The server stopped before it was listening (exit code {server.ExitCode})."
                    : "The server was not listening after 90 seconds.");
            Console.Out.WriteLine($"URL: http://127.0.0.1:{port}/?token={token}");
            Console.Out.Flush();
            stop.Task.GetAwaiter().GetResult();
            return Exit.Ok;
        }
        finally
        {
            if (!server.HasExited)
            {
                try { server.Kill(entireProcessTree: true); } catch (InvalidOperationException) { }
                server.WaitForExit(5000);
            }
        }
    }
}
