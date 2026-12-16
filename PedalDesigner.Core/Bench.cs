using System.Diagnostics;
using SpiceForge;

namespace PedalDesigner.Core;

/// <summary>What <c>pd bench</c> reports (plan/DECISIONS.md, Interfaces "bench").</summary>
public sealed record BenchResult(double MeanMicrosecondsPerSample, double OverHalfFraction, double MaxBlockFraction, long Blocks, long WarmupBlocks, long CappedSteps, long MeasuredCappedSteps = 0);

/// <summary>
/// Times SpiceForge's compiled engine block by block, as the live plug-in would run it: <c>SchematicProcessor</c> at the given
/// block size, a Stopwatch around each block, the first second of blocks left out. The input is the fixtures' test signal
/// (82.41 Hz and harmonics 2 to 5) at a 0.5 peak, and with <c>potSweep</c> every pot follows a 0.5 Hz triangle.
/// </summary>
public static class Bench
{
    public const double PotRampMilliseconds = 5;

    public static BenchResult Run(string schematicPath, double seconds, int block, bool potSweep, int rate)
    {
        if (seconds < 2)
            throw new InputException("--seconds must be at least 2 (one second of warm-up and one measured).");
        if (block < 1 || rate < 1)
            throw new InputException("--block and --rate must be positive.");
        SchematicGuard.CheckFile(schematicPath);

        SchematicProcessor processor;
        try
        {
            processor = new SchematicProcessor(schematicPath, rate, new SchematicProcessorOptions
            {
                Channels = 1,
                Oversample = 8,
                IterationCap = 8,
                Resampling = Resampling.Linear,
                PotSmoothingMilliseconds = PotRampMilliseconds,
                SwitchSmoothingMilliseconds = 0,
                DynamicControls = true,
            });
        }
        catch (ArgumentException ex)
        {
            throw new InputException(ex.Message, ex);
        }

        double peak = 0;
        for (long n = 0; n < 2L * rate; n++)
            peak = Math.Max(peak, Math.Abs(TestSample(n / (double)rate, 1.0)));
        double scale = 0.5 / peak;

        long totalBlocks = (long)(seconds * rate) / block;
        long warmupBlocks = rate / block;
        double[][] input = { new double[block] };
        double[][] output = { new double[block] };
        double blockMicroseconds = 1e6 * block / rate;
        long overHalf = 0;
        double maxFraction = 0, totalMicroseconds = 0;
        long sampleIndex = 0;
        long cappedAtWarmupEnd = 0;
        for (long b = 0; b < totalBlocks; b++)
        {
            if (b == warmupBlocks)
                cappedAtWarmupEnd = processor.CappedSteps;
            for (int n = 0; n < block; n++)
                input[0][n] = TestSample((sampleIndex + n) / (double)rate, scale);
            if (potSweep)
                foreach (PotControl pot in processor.Pots)
                    pot.Position = Triangle(sampleIndex / (double)rate);
            long start = Stopwatch.GetTimestamp();
            processor.Process(input, output, block);
            double microseconds = Stopwatch.GetElapsedTime(start).TotalMicroseconds;
            sampleIndex += block;
            for (int n = 0; n < block; n++)
                if (!double.IsFinite(output[0][n]))
                    throw new NonFiniteOutputException("non-finite");
            if (b < warmupBlocks)
                continue;
            totalMicroseconds += microseconds;
            if (microseconds > 0.5 * blockMicroseconds)
                overHalf++;
            maxFraction = Math.Max(maxFraction, microseconds / blockMicroseconds);
        }
        long measured = totalBlocks - warmupBlocks;
        return new BenchResult(totalMicroseconds / (measured * (double)block), overHalf / (double)measured, maxFraction, measured, warmupBlocks, processor.CappedSteps, processor.CappedSteps - cappedAtWarmupEnd);
    }

    private static double TestSample(double t, double scale)
    {
        double sum = 0;
        for (int k = 1; k <= 5; k++)
            sum += Math.Sin(2 * Math.PI * 82.41 * k * t) / k;
        return sum * scale;
    }

    private static double Triangle(double seconds)
    {
        double phase = (seconds * 0.5) % 1.0;
        return phase < 0.5 ? 2 * phase : 2 * (1 - phase);
    }
}
