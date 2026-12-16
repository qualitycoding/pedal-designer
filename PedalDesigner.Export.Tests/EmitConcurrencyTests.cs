using Xunit;

namespace PedalDesigner.Export.Tests;

/// <summary>The emitter reads each circuit's step tree from that circuit's own CompiledCircuit instance (D-003, PM-03), so two
/// emissions running at once must not disturb each other.</summary>
public class EmitConcurrencyTests
{
    private static string EmitEngine(string circuit, string folder, string name)
    {
        string output = Path.Combine(folder, name);
        Exporter.Emit(new ExportRequest(RepositoryFiles.Circuit(circuit), output, "Concurrency"));
        return File.ReadAllText(Path.Combine(output, "src", "Engine.cpp"));
    }

    [Fact]
    public async Task Two_circuits_emitted_concurrently_50_times_equal_their_single_threaded_emission()
    {
        string folder = Path.Combine(Path.GetTempPath(), "pd-concurrency-" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(folder);
        try
        {
            string[] circuits = { "clipper", "rc2" };
            var expected = circuits.ToDictionary(c => c, c => EmitEngine(c, folder, "single-" + c));
            Assert.NotEqual(expected["clipper"], expected["rc2"]);

            var mismatches = new System.Collections.Concurrent.ConcurrentBag<string>();
            var tasks = new List<Task>();
            for (int round = 0; round < 50; round++)
            {
                foreach (string circuit in circuits)
                {
                    int r = round;
                    string c = circuit;
                    tasks.Add(Task.Run(() =>
                    {
                        string text = EmitEngine(c, folder, $"round{r}-{c}");
                        if (text != expected[c])
                            mismatches.Add($"{c} in round {r}");
                    }));
                }
            }
            await Task.WhenAll(tasks);
            Assert.Empty(mismatches);
        }
        finally
        {
            try { Directory.Delete(folder, true); } catch (IOException) { }
        }
    }
}
