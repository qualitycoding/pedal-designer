using PedalDesigner.Core;

namespace PedalDesigner.Export;

/// <summary>The exclusive lock on <c>&lt;dir&gt;/build/.pd-lock</c> (plan/DECISIONS.md D-008): an operating-system lock the system
/// releases when its holder dies, so a second build of the same folder is refused while the first runs and never after it.</summary>
public sealed class BuildLock : IDisposable
{
    private readonly FileStream stream;

    private BuildLock(FileStream stream) => this.stream = stream;

    public static BuildLock Take(string buildFolder)
    {
        Directory.CreateDirectory(buildFolder);
        string path = Path.Combine(buildFolder, ".pd-lock");
        try
        {
            return new BuildLock(new FileStream(path, FileMode.OpenOrCreate, FileAccess.ReadWrite, FileShare.None));
        }
        catch (IOException ex)
        {
            throw new InputException($"Another build of this folder is running ('{path}' is locked).", ex);
        }
    }

    public void Dispose() => stream.Dispose();
}
