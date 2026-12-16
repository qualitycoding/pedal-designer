using System.Diagnostics;
using System.Runtime.InteropServices;
using System.Text;

namespace PedalDesigner.Export;

/// <summary>The result of a child process: its exit code and the lines it printed (standard output and error together).</summary>
public sealed record ProcessResult(int ExitCode, string Output);

/// <summary>
/// Runs the programs <c>export build</c> and <c>bench</c> start (git, cmake, compilers) and ends them with <c>pd</c>: the ones
/// still running when <c>pd</c> exits, is cancelled or is sent SIGTERM are killed with their children (plan/DECISIONS.md D-008;
/// recorded in DEVIATIONS.md as the form the Job Object takes). After a SIGKILL of <c>pd</c> children may survive; the build
/// folder's lock file keeps a second build out (see <see cref="BuildLock"/>).
/// </summary>
public static class ChildProcesses
{
    private static readonly object Gate = new();
    private static readonly HashSet<Process> Running = new();
    private static bool hooked;

    public static ProcessResult Run(string file, IEnumerable<string> arguments, string? workingDirectory = null,
        IReadOnlyDictionary<string, string>? environment = null, Action<string>? onLine = null)
    {
        Hook();
        var info = new ProcessStartInfo(file)
        {
            RedirectStandardOutput = true,
            RedirectStandardError = true,
            RedirectStandardInput = true,
            UseShellExecute = false,
            CreateNoWindow = true,
        };
        if (workingDirectory != null)
            info.WorkingDirectory = workingDirectory;
        foreach (string a in arguments)
            info.ArgumentList.Add(a);
        if (environment != null)
        {
            info.Environment.Clear();
            foreach ((string key, string value) in environment)
                info.Environment[key] = value;
        }

        var text = new StringBuilder();
        var sync = new object();
        void Add(string? line)
        {
            if (line == null)
                return;
            lock (sync)
                text.AppendLine(line);
            onLine?.Invoke(line);
        }

        using var process = new Process { StartInfo = info };
        process.OutputDataReceived += (_, e) => Add(e.Data);
        process.ErrorDataReceived += (_, e) => Add(e.Data);
        process.Start();
        lock (Gate)
            Running.Add(process);
        try
        {
            process.StandardInput.Close();
            process.BeginOutputReadLine();
            process.BeginErrorReadLine();
            process.WaitForExit();
        }
        finally
        {
            lock (Gate)
                Running.Remove(process);
        }
        lock (sync)
            return new ProcessResult(process.ExitCode, text.ToString());
    }

    public static void KillAll()
    {
        Process[] processes;
        lock (Gate)
            processes = Running.ToArray();
        foreach (Process p in processes)
        {
            try { p.Kill(entireProcessTree: true); } catch (Exception ex) when (ex is InvalidOperationException or System.ComponentModel.Win32Exception or NotSupportedException) { }
        }
    }

    private static void Hook()
    {
        lock (Gate)
        {
            if (hooked)
                return;
            hooked = true;
        }
        AppDomain.CurrentDomain.ProcessExit += (_, _) => KillAll();
        Console.CancelKeyPress += (_, _) => KillAll();
        PosixSignalRegistration.Create(PosixSignal.SIGTERM, _ => KillAll());
    }
}
