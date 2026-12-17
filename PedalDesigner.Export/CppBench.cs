using System.Diagnostics;
using System.Globalization;
using System.Text.Json.Nodes;
using PedalDesigner.Core;

namespace PedalDesigner.Export;

/// <summary>
/// <c>pd bench --engine cpp</c>: compiles an export's <c>harness/pd_engine_bench.cpp</c> with its <c>src/Engine.cpp</c> and runs it
/// (plan/PLAN.md S-011 action 1). The compiler is <c>CXX</c> if set, else <c>g++</c>, else <c>cl</c> on the PATH.
/// </summary>
public static class CppBench
{
    public static JsonObject Run(string exportDir, double seconds, int block, bool potSweep, int rate)
    {
        string harness = Path.Combine(exportDir, "harness", "pd_engine_bench.cpp");
        string engine = Path.Combine(exportDir, "src", "Engine.cpp");
        if (!File.Exists(harness) || !File.Exists(engine))
            throw new InputException($"'{exportDir}' is not an export folder: harness/pd_engine_bench.cpp or src/Engine.cpp is missing.");

        string work = Path.Combine(Path.GetTempPath(), "pd-bench-" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(work);
        try
        {
            string exe = Path.Combine(work, OperatingSystem.IsWindows() ? "pd_engine_bench.exe" : "pd_engine_bench");
            Compile(exportDir, harness, engine, exe, work);
            var args = new List<string> { "--seconds", seconds.ToString("R", CultureInfo.InvariantCulture), "--block", block.ToString(CultureInfo.InvariantCulture), "--rate", rate.ToString(CultureInfo.InvariantCulture) };
            if (potSweep)
                args.Add("--pot-sweep");
            (int exit, string stdout, string stderr) = RunProcess(exe, args, work);
            if (exit == 6)
                throw new NonFiniteOutputException("non-finite");
            if (exit != 0)
                throw new InputException($"pd_engine_bench exited {exit}: {Tail(stderr + stdout)}");
            JsonObject result = JsonNode.Parse(stdout.Trim())?.AsObject() ?? throw new InvalidOperationException("pd_engine_bench printed no JSON object.");
            long recoveries = result["recoveries"]?.GetValue<long>() ?? 0;
            result.Remove("recoveries");
            if (recoveries != 0)
                throw new NonFiniteOutputException("non-finite");
            return result;
        }
        finally
        {
            try { Directory.Delete(work, true); } catch (IOException) { } catch (UnauthorizedAccessException) { }
        }
    }

    private static void Compile(string exportDir, string harness, string engine, string exe, string work)
    {
        string? compiler = Environment.GetEnvironmentVariable("CXX");
        if (string.IsNullOrWhiteSpace(compiler))
            compiler = OnPath("g++") ? "g++" : OnPath("cl") ? "cl" : throw new InputException("No C++ compiler: set CXX, or put g++ or cl on the PATH.");
        string include = Path.Combine(exportDir, "src");
        bool msvc = Path.GetFileNameWithoutExtension(compiler).Equals("cl", StringComparison.OrdinalIgnoreCase);
        var args = msvc
            ? new List<string> { "/nologo", "/std:c++17", "/O2", "/fp:precise", "/EHsc", "/I" + include, harness, engine, "/Fe" + exe, "/Fo" + work + Path.DirectorySeparatorChar }
            : new List<string> { "-std=c++17", "-O2", "-ffp-contract=off", "-I", include, harness, engine, "-o", exe };
        (int exit, string stdout, string stderr) = RunProcess(compiler, args, work);
        if (exit != 0)
            throw new InputException($"The exported engine did not compile with {compiler}: {Tail(stdout + stderr)}");
    }

    private static bool OnPath(string program)
    {
        string[] names = OperatingSystem.IsWindows() ? new[] { program + ".exe" } : new[] { program };
        foreach (string folder in (Environment.GetEnvironmentVariable("PATH") ?? "").Split(Path.PathSeparator, StringSplitOptions.RemoveEmptyEntries))
            foreach (string name in names)
                if (File.Exists(Path.Combine(folder.Trim('"'), name)))
                    return true;
        return false;
    }

    private static (int Exit, string Stdout, string Stderr) RunProcess(string file, IEnumerable<string> args, string workingDirectory)
    {
        var info = new ProcessStartInfo(file)
        {
            WorkingDirectory = workingDirectory,
            RedirectStandardOutput = true,
            RedirectStandardError = true,
            UseShellExecute = false,
        };
        foreach (string a in args)
            info.ArgumentList.Add(a);
        using Process process = Process.Start(info) ?? throw new InvalidOperationException($"Could not start {file}.");
        Task<string> err = process.StandardError.ReadToEndAsync();
        string output = process.StandardOutput.ReadToEnd();
        process.WaitForExit();
        return (process.ExitCode, output, err.Result);
    }

    private static string Tail(string text) => text.Length <= 1500 ? text.Trim() : "..." + text[^1500..].Trim();
}
