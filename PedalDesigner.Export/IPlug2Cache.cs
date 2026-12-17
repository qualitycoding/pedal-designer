using PedalDesigner.Core;

namespace PedalDesigner.Export;

/// <summary>
/// The cached copy of iPlug2 and the VST3 SDK at their pinned commits (plan/DECISIONS.md D-008 "Cache"). The fetch is made with
/// plain <c>git</c> calls by <c>pd</c> itself, so no bash is needed on Windows. It is serialised by an operating-system lock on
/// <c>&lt;cache&gt;/lock</c>, which the system releases if the process dies, and it clones into <c>&lt;cache&gt;/tmp-*</c> and renames
/// into place, so a half-finished fetch is never taken for a complete one.
/// </summary>
public static class IPlug2Cache
{
    public const string IPlug2Url = "https://github.com/iPlug2/iPlug2";
    public const string Vst3SdkUrl = "https://github.com/steinbergmedia/vst3sdk";
    public const string Vst3SdkCommit = "3cdf9ca5d1f5b1b21e0a86832aa4abe55607bd96";
    private const string SdkFolder = "Dependencies/IPlug/VST3_SDK";

    private static readonly string[] SdkFiles =
    {
        "base/source/fobject.h", "pluginterfaces/vst/ivstaudioprocessor.h", "public.sdk/source/vst/vstsinglecomponenteffect.h",
        "public.sdk/source/main/pluginfactory.cpp", "cmake",
    };

    public static string CacheFolder()
    {
        string? fromEnvironment = System.Environment.GetEnvironmentVariable("PD_CACHE_DIR");
        if (!string.IsNullOrWhiteSpace(fromEnvironment))
            return Path.GetFullPath(fromEnvironment);
        if (OperatingSystem.IsWindows())
            return Path.Combine(System.Environment.GetFolderPath(System.Environment.SpecialFolder.LocalApplicationData), "pedal-designer", "cache");
        return Path.Combine(System.Environment.GetFolderPath(System.Environment.SpecialFolder.UserProfile), ".cache", "pedal-designer");
    }

    /// <summary>The iPlug2 folder, fetched into the cache if it is not there or fails verification.</summary>
    public static string Ensure(string git, IReadOnlyDictionary<string, string>? environment, Action<string>? progress)
    {
        string cache = CacheFolder();
        Directory.CreateDirectory(cache);
        using FileStream gate = TakeLock(Path.Combine(cache, "lock"));
        RemoveLeftovers(cache, progress);

        string target = Path.Combine(cache, "iPlug2-" + Exporter.IPlug2Commit[..7]);
        if (Directory.Exists(target))
        {
            string? problem = Verify(git, environment, target);
            if (problem == null)
            {
                progress?.Invoke($"Using the cached iPlug2 at {target}.");
                return target;
            }
            progress?.Invoke($"The cached iPlug2 failed verification ({problem}); fetching it again.");
            if (!DeleteFolder(target, out string? whyNot))
                throw new InvalidOperationException($"The cached iPlug2 at {target} failed verification and could not be deleted: {whyNot}");
        }

        string temporary = Path.Combine(cache, "tmp-" + Guid.NewGuid().ToString("N")[..12]);
        progress?.Invoke($"Fetching iPlug2 and the VST3 SDK into {cache} (this takes a few minutes the first time).");
        try
        {
            string iplug2 = Path.Combine(temporary, "iPlug2");
            Directory.CreateDirectory(temporary);
            Git(git, environment, temporary, progress, "-c", "core.longpaths=true", "clone", "--quiet", IPlug2Url, iplug2);
            Git(git, environment, iplug2, progress, "checkout", "--quiet", Exporter.IPlug2Commit);
            string sdkTemporary = Path.Combine(iplug2, "Dependencies", "IPlug", "VST3_SDK.tmp");
            Git(git, environment, temporary, progress, "-c", "core.longpaths=true", "clone", "--quiet", "--branch", Exporter.Vst3SdkTag, Vst3SdkUrl, sdkTemporary);
            string head = Git(git, environment, sdkTemporary, progress, "rev-parse", "HEAD").Trim();
            if (head != Vst3SdkCommit)
                throw new InvalidOperationException($"The VST3 SDK tag {Exporter.Vst3SdkTag} is at {head}, not {Vst3SdkCommit}.");
            Git(git, environment, sdkTemporary, progress, "-c", "core.longpaths=true", "submodule", "update", "--quiet", "--init", "base", "pluginterfaces", "public.sdk", "cmake");
            // iPlug2 keeps a placeholder README in VST3_SDK; the verified folder takes its place.
            string sdk = Path.Combine(iplug2, "Dependencies", "IPlug", "VST3_SDK");
            DeleteFolder(sdk);
            Directory.Move(sdkTemporary, sdk);
            string? problem = Verify(git, environment, iplug2);
            if (problem != null)
                throw new InvalidOperationException("The fetched iPlug2 failed verification: " + problem);
            Rename(iplug2, target);
            return target;
        }
        finally
        {
            DeleteFolder(temporary);
        }
    }

    /// <summary>Null when the folder is a complete iPlug2 at the pinned commit with the SDK at its commit; else what is wrong.</summary>
    public static string? Verify(string git, IReadOnlyDictionary<string, string>? environment, string iplug2)
    {
        try
        {
            if (Git(git, environment, iplug2, null, "rev-parse", "HEAD").Trim() != Exporter.IPlug2Commit)
                return "iPlug2 is not at " + Exporter.IPlug2Commit;
            string changed = Git(git, environment, iplug2, null, "status", "--porcelain", "--", ".", ":(exclude)" + SdkFolder).Trim();
            if (changed.Length > 0)
                return "iPlug2 has local changes: " + Head(changed);
            string sdk = Path.Combine(iplug2, "Dependencies", "IPlug", "VST3_SDK");
            foreach (string file in SdkFiles)
                if (!File.Exists(Path.Combine(sdk, file)) && !Directory.Exists(Path.Combine(sdk, file)))
                    return "the VST3 SDK lacks " + file;
            if (Git(git, environment, sdk, null, "rev-parse", "HEAD").Trim() != Vst3SdkCommit)
                return "the VST3 SDK is not at " + Vst3SdkCommit;
            // The SDK's own files; its submodules are checked against the commits it records (below), not by their working trees,
            // which Windows checkouts report as modified for reasons of line endings and timestamps (observed on windows-2022).
            string sdkChanged = Git(git, environment, sdk, null, "status", "--porcelain", "--ignore-submodules=all").Trim();
            if (sdkChanged.Length > 0)
                return "the VST3 SDK has local changes: " + Head(sdkChanged);
            foreach (string line in Git(git, environment, sdk, null, "submodule", "status", "base", "pluginterfaces", "public.sdk", "cmake").Split('\n', StringSplitOptions.RemoveEmptyEntries))
                if (line.Length == 0 || line[0] != ' ')
                    return "a VST3 SDK submodule is not at its recorded commit: " + line.Trim();
            return null;
        }
        catch (InvalidOperationException ex)
        {
            return ex.Message;
        }
    }

    private static string Git(string git, IReadOnlyDictionary<string, string>? environment, string folder, Action<string>? progress, params string[] arguments)
    {
        // No line-ending conversion, whatever the user's git is set to: the verification compares the files with the pinned commits,
        // and a Windows checkout with core.autocrlf=true reports files committed with CRLF as modified.
        string[] full = new[] { "-c", "core.autocrlf=false" }.Concat(arguments).ToArray();
        ProcessResult result = ChildProcesses.Run(git, full, folder, environment, progress);
        if (result.ExitCode != 0)
            throw new InvalidOperationException($"git {string.Join(' ', arguments.Take(3))} failed ({result.ExitCode}): {Tail(result.Output)}");
        return result.Output;
    }

    private static string Head(string text) => text.Length <= 300 ? text.Replace('\n', ';') : text[..300].Replace('\n', ';') + "...";

    private static string Tail(string text) => text.Length <= 600 ? text.Trim() : "..." + text[^600..].Trim();

    // The lock is held for the whole fetch; a second pd waits for it. The system releases it if the holder dies.
    private static FileStream TakeLock(string path)
    {
        DateTime giveUp = DateTime.UtcNow.AddMinutes(30);
        while (true)
        {
            try
            {
                return new FileStream(path, FileMode.OpenOrCreate, FileAccess.ReadWrite, FileShare.None);
            }
            catch (IOException) when (DateTime.UtcNow < giveUp)
            {
                Thread.Sleep(500);
            }
        }
    }

    // A fetch that was killed leaves its tmp-* folder behind; it goes first, read-only attributes cleared (git objects are).
    private static void RemoveLeftovers(string cache, Action<string>? progress)
    {
        foreach (string folder in Directory.EnumerateDirectories(cache, "tmp-*"))
        {
            if (!DeleteFolder(folder))
                progress?.Invoke($"Could not delete the leftover '{folder}'; leaving it.");
        }
    }

    private static bool DeleteFolder(string folder) => DeleteFolder(folder, out _);

    private static bool DeleteFolder(string folder, out string? problem)
    {
        problem = null;
        if (!Directory.Exists(folder))
            return true;
        try
        {
            foreach (string file in Directory.EnumerateFiles(folder, "*", SearchOption.AllDirectories))
                File.SetAttributes(file, FileAttributes.Normal);
            Directory.Delete(folder, true);
            return true;
        }
        catch (Exception ex) when (ex is IOException or UnauthorizedAccessException)
        {
            problem = ex.Message;
            return false;
        }
    }

    // Windows indexers and antivirus can hold a freshly written folder: up to 3 tries, 2 s apart (PM4-10).
    private static void Rename(string from, string to)
    {
        for (int attempt = 1; ; attempt++)
        {
            try
            {
                Directory.Move(from, to);
                return;
            }
            catch (Exception ex) when (attempt < 3 && ex is IOException or UnauthorizedAccessException)
            {
                Thread.Sleep(2000);
            }
        }
    }
}
