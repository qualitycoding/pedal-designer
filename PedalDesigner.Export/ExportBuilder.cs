using System.Security.Cryptography;
using System.Text.Json.Nodes;
using PedalDesigner.Core;

namespace PedalDesigner.Export;

/// <summary><c>pd export build</c> (plan/DECISIONS.md D-004, D-008): checks the toolchain before anything else, then configures and
/// builds the VST3 target of an exported folder and finds the bundle.</summary>
public static class ExportBuilder
{
    /// <summary>The folder name of a bundle: the manifest's name with spaces as underscores, a hyphen, and the four-character code.</summary>
    public static string ProjectName(string name, string pluginId) => name.Replace(' ', '_') + "-" + PluginIdentity.FourCharacterCode(pluginId);

    public static JsonObject Build(string exportDirectory, string? iplug2Directory, Action<string>? progress = null)
    {
        string dir = Path.GetFullPath(exportDirectory);
        if (!File.Exists(Path.Combine(dir, "export.json")))
            throw new InputException($"'{dir}' is not an export folder: export.json is missing.");

        // The toolchain is looked for before anything else (exit 5 lists what is missing, and nothing is built).
        ToolchainInfo toolchain = Toolchain.Detect(needGit: iplug2Directory == null);

        JsonObject manifest = JsonNode.Parse(File.ReadAllText(Path.Combine(dir, "export.json")))?.AsObject()
            ?? throw new InputException("export.json is not a JSON object.");
        string name = manifest["name"]?.GetValue<string>() ?? throw new InputException("export.json has no name.");
        string pluginId = manifest["plugin_id"]?.GetValue<string>() ?? throw new InputException("export.json has no plugin_id.");
        NameRules.Check(name, "Plug-in name");
        if (!System.Text.RegularExpressions.Regex.IsMatch(pluginId, "^[0-9a-fA-F]{1,64}$"))
            throw new InputException("export.json: plugin_id is not a hexadecimal identifier.");
        string engineFile = Path.Combine(dir, "src", "Engine.cpp");
        if (!File.Exists(engineFile))
            throw new InputException("src/Engine.cpp is missing from the export folder.");
        string hash = Convert.ToHexString(SHA256.HashData(File.ReadAllBytes(engineFile))).ToLowerInvariant();
        if (!string.Equals(hash, manifest["engine_sha256"]?.GetValue<string>(), StringComparison.Ordinal))
            throw new InputException("src/Engine.cpp does not match the engine_sha256 in export.json; it was changed after the export.");

        string iplug2 = iplug2Directory != null ? Path.GetFullPath(iplug2Directory) : IPlug2Cache.Ensure(toolchain.Git!, null, progress);
        if (!File.Exists(Path.Combine(iplug2, "iPlug2.cmake")))
            throw new InputException($"'{iplug2}' is not an iPlug2 folder: iPlug2.cmake is missing.");

        string project = ProjectName(name, pluginId);
        string buildFolder = Path.Combine(dir, "build");
        using BuildLock buildLock = BuildLock.Take(buildFolder);

        progress?.Invoke("Configuring");
        var configure = new List<string> { "-S", dir, "-B", buildFolder };
        configure.AddRange(toolchain.GeneratorArguments);
        configure.Add("-DIPLUG_DEPLOY_PLUGINS=OFF");
        configure.Add("-DIPLUG2_DIR=" + iplug2.Replace('\\', '/'));
        Run(toolchain, configure, dir, "configure", progress);

        progress?.Invoke("Building " + project);
        var build = new List<string> { "--build", buildFolder, "--target", project + "-vst3" };
        if (toolchain.MultiConfig)
        {
            build.Add("--config");
            build.Add("Release");
        }
        Run(toolchain, build, dir, "build", progress);

        string bundle = FindBundle(buildFolder, project)
            ?? throw new InvalidOperationException($"The build finished but there is no {project}.vst3 with its binary under '{buildFolder}'.");
        return new JsonObject { ["vst3"] = bundle };
    }

    private static void Run(ToolchainInfo toolchain, IEnumerable<string> arguments, string workingDirectory, string what, Action<string>? progress)
    {
        ProcessResult result = ChildProcesses.Run(toolchain.CMake, arguments, workingDirectory, toolchain.Environment, progress);
        if (result.ExitCode != 0)
        {
            string tail = result.Output.Length <= 3000 ? result.Output : "..." + result.Output[^3000..];
            throw new InvalidOperationException($"cmake {what} failed (exit {result.ExitCode}): {tail.Trim()}");
        }
    }

    /// <summary>The bundle folder <c>&lt;project&gt;.vst3</c> under the build folder that holds the asserted binary, or null.</summary>
    public static string? FindBundle(string buildFolder, string project)
    {
        string binary = OperatingSystem.IsWindows()
            ? Path.Combine("Contents", "x86_64-win", project + ".vst3")
            : Path.Combine("Contents", "x86_64-linux", project + ".so");
        return Directory.EnumerateDirectories(buildFolder, project + ".vst3", SearchOption.AllDirectories)
            .Where(d => File.Exists(Path.Combine(d, binary)))
            .OrderBy(d => d, StringComparer.Ordinal)
            .FirstOrDefault();
    }
}
