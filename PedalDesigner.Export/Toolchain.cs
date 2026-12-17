using System.Text;
using System.Text.RegularExpressions;

namespace PedalDesigner.Export;

/// <summary>What <c>export build</c> needs is not there (exit 5). <see cref="Missing"/> lists each piece in plain words.</summary>
public sealed class ToolchainMissingException : Exception
{
    public IReadOnlyList<string> Missing { get; }

    public ToolchainMissingException(IReadOnlyList<string> missing)
        : base("The toolchain for building the plug-in is missing: " + string.Join(", ", missing) + ".") => Missing = missing;
}

/// <summary>The tools a build uses, found. On Windows <see cref="Environment"/> is the environment of vcvars64.bat.</summary>
public sealed record ToolchainInfo(string CMake, IReadOnlyList<string> GeneratorArguments, bool MultiConfig, IReadOnlyDictionary<string, string>? Environment, string? Git);

/// <summary>Finds the build tools as plan/DECISIONS.md D-008 "Toolchain detection" states (PM-09, PM3-10).</summary>
public static class Toolchain
{
    private static readonly string[] LinuxModules = { "gtk+-3.0", "x11", "gl", "freetype2", "fontconfig" };

    public static ToolchainInfo Detect(bool needGit)
    {
        var missing = new List<string>();
        ToolchainInfo? info = OperatingSystem.IsWindows() ? DetectWindows(needGit, missing) : DetectUnix(needGit, missing);
        if (missing.Count > 0 || info == null)
            throw new ToolchainMissingException(missing);
        return info;
    }

    // ---- Linux (and other Unix) ----

    private static ToolchainInfo? DetectUnix(bool needGit, List<string> missing)
    {
        string path = System.Environment.GetEnvironmentVariable("PATH") ?? "";
        string? cmake = FindOnPath("cmake", path);
        if (cmake == null)
            missing.Add("cmake");
        string? ninja = FindOnPath("ninja", path);
        if (ninja == null)
            missing.Add("ninja");
        string? pkg = FindOnPath("pkg-config", path);
        if (pkg == null)
            missing.Add("pkg-config");
        if (new[] { "g++", "clang++", "c++" }.All(c => FindOnPath(c, path) == null))
            missing.Add("a C++ compiler (g++ or clang++)");
        string? git = FindOnPath("git", path);
        if (needGit && git == null)
            missing.Add("git");
        if (pkg != null)
        {
            ProcessResult all = ChildProcesses.Run(pkg, new[] { "--exists" }.Concat(LinuxModules));
            if (all.ExitCode != 0)
                foreach (string module in LinuxModules)
                    if (ChildProcesses.Run(pkg, new[] { "--exists", module }).ExitCode != 0)
                        missing.Add("the development files of " + module + " (pkg-config module)");
        }
        if (missing.Count > 0)
            return null;
        return new ToolchainInfo(cmake!, new[] { "-G", "Ninja", "-DCMAKE_BUILD_TYPE=Release" }, false, null, git);
    }

    // ---- Windows ----

    private static ToolchainInfo? DetectWindows(bool needGit, List<string> missing)
    {
        string? install = FindVisualStudio();
        IReadOnlyDictionary<string, string>? env = null;
        int major = 0;
        if (install == null)
            missing.Add("Visual Studio 2022 or later with the C++ tools (Microsoft.VisualStudio.Component.VC.Tools.x86.x64)");
        else
        {
            major = VisualStudioMajor(install);
            env = LoadVcvars(install);
            if (env == null)
                missing.Add("the Visual C++ environment (vcvars64.bat in " + install + " did not run)");
        }
        // Visual Studio's own copies of cmake and ninja count: they are on the PATH that vcvars64.bat set.
        string path = env != null && env.TryGetValue("PATH", out string? p) ? p : System.Environment.GetEnvironmentVariable("PATH") ?? "";
        string? cmake = FindOnPath("cmake", path);
        if (cmake == null)
            missing.Add("cmake");
        string? ninja = FindOnPath("ninja", path);
        string? git = FindOnPath("git", System.Environment.GetEnvironmentVariable("PATH") ?? "");
        if (needGit && git == null)
            missing.Add("git");
        if (missing.Count > 0 || env == null || cmake == null)
            return null;
        string[] generator;
        if (ninja != null)
            generator = new[] { "-G", "Ninja", "-DCMAKE_BUILD_TYPE=Release" };
        else
        {
            ProcessResult help = ChildProcesses.Run(cmake, new[] { "--help" }, environment: env);
            string[]? chosen = ChooseVisualStudioGenerator(help.Output, major);
            if (chosen == null)
            {
                missing.Add($"ninja, or a CMake with a Visual Studio {major} generator");
                return null;
            }
            generator = chosen;
        }
        return new ToolchainInfo(cmake, generator, ninja == null, env, git);
    }

    /// <summary>The Visual Studio generator arguments for the found version, from the generators <c>cmake --help</c> lists, or null when
    /// CMake has none for it.</summary>
    public static string[]? ChooseVisualStudioGenerator(string cmakeHelp, int visualStudioMajor)
    {
        foreach (Match m in Regex.Matches(cmakeHelp, @"Visual Studio (\d+) (\d{4})"))
            if (int.Parse(m.Groups[1].Value, System.Globalization.CultureInfo.InvariantCulture) == visualStudioMajor)
                return new[] { "-G", m.Value, "-A", "x64" };
        return null;
    }

    /// <summary>The first line of vswhere's output that names a folder, or null.</summary>
    public static string? FirstInstallationPath(string vswhereOutput) =>
        vswhereOutput.Split('\n').Select(l => l.Trim()).FirstOrDefault(l => l.Length > 0);

    private static string? FindVisualStudio()
    {
        string? x86 = System.Environment.GetEnvironmentVariable("ProgramFiles(x86)");
        if (string.IsNullOrEmpty(x86))
            return null;
        string vswhere = Path.Combine(x86, "Microsoft Visual Studio", "Installer", "vswhere.exe");
        if (!File.Exists(vswhere))
            return null;
        ProcessResult result = ChildProcesses.Run(vswhere, new[]
        {
            "-products", "*", "-requires", "Microsoft.VisualStudio.Component.VC.Tools.x86.x64", "-property", "installationPath",
        });
        string? install = result.ExitCode == 0 ? FirstInstallationPath(result.Output) : null;
        return install != null && Directory.Exists(install) ? install : null;
    }

    private static int VisualStudioMajor(string install)
    {
        string? x86 = System.Environment.GetEnvironmentVariable("ProgramFiles(x86)");
        string vswhere = Path.Combine(x86 ?? "", "Microsoft Visual Studio", "Installer", "vswhere.exe");
        ProcessResult result = ChildProcesses.Run(vswhere, new[]
        {
            "-products", "*", "-requires", "Microsoft.VisualStudio.Component.VC.Tools.x86.x64", "-property", "installationVersion",
        });
        string? version = result.ExitCode == 0 ? FirstInstallationPath(result.Output) : null;
        return version != null && int.TryParse(version.Split('.')[0], out int major) ? major : 17;
    }

    private static IReadOnlyDictionary<string, string>? LoadVcvars(string install)
    {
        string vcvars = Path.Combine(install, "VC", "Auxiliary", "Build", "vcvars64.bat");
        if (!File.Exists(vcvars))
            return null;
        string bat = Path.Combine(Path.GetTempPath(), "pd-vcvars-" + Guid.NewGuid().ToString("N") + ".bat");
        try
        {
            File.WriteAllText(bat, "@echo off\r\ncall \"" + vcvars + "\" >nul\r\nif errorlevel 1 exit /b 1\r\nset\r\n", new UTF8Encoding(false));
            string cmd = System.Environment.GetEnvironmentVariable("ComSpec") ?? "cmd.exe";
            ProcessResult result = ChildProcesses.Run(cmd, new[] { "/d", "/c", bat });
            if (result.ExitCode != 0)
                return null;
            var env = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
            foreach (string line in result.Output.Split('\n'))
            {
                int at = line.IndexOf('=');
                if (at > 0)
                    env[line[..at]] = line[(at + 1)..].TrimEnd('\r');
            }
            return env.ContainsKey("INCLUDE") && env.ContainsKey("LIB") ? env : null;
        }
        finally
        {
            try { File.Delete(bat); } catch (IOException) { }
        }
    }

    /// <summary>The program on a PATH-style list, or null. On Windows the extensions of PATHEXT are tried.</summary>
    public static string? FindOnPath(string name, string path)
    {
        string[] extensions = OperatingSystem.IsWindows() ? new[] { ".exe", ".cmd", ".bat", ".com" } : new[] { "" };
        foreach (string folder in path.Split(Path.PathSeparator, StringSplitOptions.RemoveEmptyEntries))
        {
            string trimmed = folder.Trim().Trim('"');
            foreach (string extension in extensions)
            {
                string candidate;
                try { candidate = Path.Combine(trimmed, name + extension); }
                catch (ArgumentException) { continue; }
                if (File.Exists(candidate) && (OperatingSystem.IsWindows() || IsExecutable(candidate)))
                    return candidate;
            }
        }
        return null;
    }

    private static bool IsExecutable(string file)
    {
        try
        {
            return (File.GetUnixFileMode(file) & (UnixFileMode.UserExecute | UnixFileMode.GroupExecute | UnixFileMode.OtherExecute)) != 0;
        }
        catch (IOException)
        {
            return false;
        }
    }
}
