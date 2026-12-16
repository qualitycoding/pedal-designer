using System.Text.Json.Nodes;
using PedalDesigner.Core;
using PedalDesigner.Export;

namespace PedalDesigner.Cli;

/// <summary>
/// <c>pd bench &lt;schematic&gt; --seconds S [--block 128] [--pot-sweep] [--rate R] [--engine csharp|cpp --export-dir &lt;dir&gt;]</c>
/// (plan/DECISIONS.md, Interfaces "bench"). A non-finite output sample, or a recovery inside the exported engine, is exit 6.
/// </summary>
internal static class BenchCommand
{
    private const string Usage = "pd bench <schematic> --seconds S [--block 128] [--pot-sweep] [--rate R] [--engine csharp|cpp --export-dir <dir>]";

    public static int Run(string[] args)
    {
        var line = new CommandLine(args, new[] { "--seconds", "--block", "--rate", "--engine", "--export-dir" }, new[] { "--pot-sweep" });
        line.ExpectPositional(1, Usage);
        double seconds = line.Double("--seconds", 10);
        int block = line.Int("--block", 128);
        int rate = line.Int("--rate", 48000);
        bool sweep = line.Flag("--pot-sweep");
        string engine = line.Value("--engine") ?? "csharp";
        if (seconds < 2)
            throw new UsageException("--seconds must be at least 2: the first second is warm-up and is not measured.");
        if (block < 1 || rate < 1)
            throw new UsageException("--block and --rate must be positive.");
        if (engine is not ("csharp" or "cpp"))
            throw new UsageException("--engine is csharp or cpp.");

        if (engine == "cpp")
        {
            string dir = line.Value("--export-dir") ?? throw new UsageException("--engine cpp needs --export-dir <dir>.");
            return Output.Json(CppBench.Run(dir, seconds, block, sweep, rate));
        }
        BenchResult result = Bench.Run(line.Positional[0], seconds, block, sweep, rate);
        return Output.Json(new JsonObject
        {
            ["mean_us_per_sample"] = result.MeanMicrosecondsPerSample,
            ["over_half_fraction"] = result.OverHalfFraction,
            ["max_block_fraction"] = result.MaxBlockFraction,
            ["blocks"] = result.Blocks,
            ["warmup_blocks"] = result.WarmupBlocks,
            ["capped_steps"] = result.CappedSteps,
        });
    }
}
