namespace PedalDesigner.Export.Tests;

internal static class RepositoryFiles
{
    /// <summary>The frozen fixture circuit of that name: the repository root is the nearest folder above the test binaries
    /// that holds tests/fixtures/circuits.</summary>
    public static string Circuit(string name)
    {
        for (DirectoryInfo? dir = new(AppContext.BaseDirectory); dir != null; dir = dir.Parent)
        {
            string candidate = Path.Combine(dir.FullName, "tests", "fixtures", "circuits", name + ".schx");
            if (File.Exists(candidate))
                return candidate;
        }
        throw new FileNotFoundException($"tests/fixtures/circuits/{name}.schx was not found above {AppContext.BaseDirectory}");
    }
}
