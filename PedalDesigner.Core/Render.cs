using SpiceForge;

namespace PedalDesigner.Core;

/// <summary>A control moved while rendering: at <see cref="Seconds"/>, a pot to a wiper position or a switch to a position.</summary>
public readonly record struct RenderEvent(double Seconds, bool IsPot, string Name, double Value);

/// <summary>What <c>pd render</c> asks for (plan/DECISIONS.md, Interfaces).</summary>
public sealed class RenderOptions
{
    public int Rate { get; init; } = 48000;

    /// <summary>Circuit steps per sample. 8 unless asked (D-003).</summary>
    public int Oversample { get; init; } = 8;

    /// <summary>The Newton iteration cap per step. 8 (D-003).</summary>
    public int IterationCap { get; init; } = 8;

    /// <summary>How long a pot move is spread over; 0 is exactly on its sample.</summary>
    public double PotRampMilliseconds { get; init; }

    public IReadOnlyDictionary<string, double> Pots { get; init; } = new Dictionary<string, double>();

    public IReadOnlyDictionary<string, int> Switches { get; init; } = new Dictionary<string, int>();

    public IReadOnlyList<RenderEvent> Events { get; init; } = Array.Empty<RenderEvent>();
}

/// <summary>The output of a render.</summary>
public sealed record RenderResult(double[] Output, int SampleRate, long CappedSteps);

/// <summary>
/// Renders one channel of samples through a schematic with SpiceForge's compiled engine, as SpiceForgeRenderer does
/// (SpiceForgeRenderer/Program.cs at 73b0f3f, its automation loop): LinearOversampler, <c>Oversample</c> steps per sample,
/// the iteration cap, pots and switches as runtime parameters held where the schematic or the options put them, and
/// control events split into the block exactly at their sample.
/// </summary>
public static class Render
{
    private const int BlockSize = 4096;

    public static RenderResult Run(string schematicPath, ReadOnlySpan<double> input, RenderOptions options)
    {
        if (options.Rate < 1)
            throw new InputException($"The sample rate must be positive, not {options.Rate}.");
        if (options.Oversample < 1)
            throw new InputException($"The oversampling must be at least 1, not {options.Oversample}.");
        SchematicGuard.CheckFile(schematicPath);

        SchematicProcessor processor;
        try
        {
            processor = new SchematicProcessor(schematicPath, options.Rate, new SchematicProcessorOptions
            {
                Channels = 1,
                Oversample = options.Oversample,
                IterationCap = options.IterationCap,
                Resampling = Resampling.Linear,
                PotSmoothingMilliseconds = options.PotRampMilliseconds,
                SwitchSmoothingMilliseconds = 0,
                PotPositions = options.Pots,
                SwitchPositions = options.Switches,
                DynamicControls = true,
            });
        }
        catch (ArgumentException ex)
        {
            throw new InputException(ex.Message, ex);
        }

        var events = options.Events
            .Select((e, order) => (e, order))
            .OrderBy(x => x.e.Seconds).ThenBy(x => x.order)
            .Select(x => (Sample: (long)Math.Round(x.e.Seconds * options.Rate), Set: Control(processor, x.e)))
            .ToList();

        int latency = processor.Latency;
        int skip = latency, tail = latency;
        int total = input.Length;
        var output = new double[total];
        int written = 0;

        double[][] blockIn = { new double[BlockSize] };
        double[][] blockOut = { new double[BlockSize] };
        double[][] partIn = { new double[BlockSize] };
        double[][] partOut = { new double[BlockSize] };
        long frames = 0;
        int nextEvent = 0;
        int consumed = 0;
        while (true)
        {
            int count = Math.Min(BlockSize, total - consumed);
            if (count <= 0)
            {
                if (tail == 0)
                    break;
                count = Math.Min(tail, BlockSize);
                tail -= count;
                Array.Clear(blockIn[0], 0, count);
            }
            else
            {
                input.Slice(consumed, count).CopyTo(blockIn[0]);
                consumed += count;
            }

            // Split the block where events fall, so each takes effect on its own sample.
            var cuts = new SortedSet<int> { 0, count };
            for (int k = nextEvent; k < events.Count && events[k].Sample < frames + count; k++)
                cuts.Add((int)Math.Max(0, events[k].Sample - frames));
            int[] bounds = cuts.ToArray();
            for (int part = 0; part + 1 < bounds.Length; part++)
            {
                int start = bounds[part], length = bounds[part + 1] - start;
                for (; nextEvent < events.Count && events[nextEvent].Sample <= frames + start; nextEvent++)
                    events[nextEvent].Set();
                if (length == 0)
                    continue;
                if (start == 0 && length == count)
                    processor.Process(blockIn, blockOut, count);
                else
                {
                    Array.Copy(blockIn[0], start, partIn[0], 0, length);
                    processor.Process(partIn, partOut, length);
                    Array.Copy(partOut[0], 0, blockOut[0], start, length);
                }
            }

            int dropped = Math.Min(skip, count);
            skip -= dropped;
            for (int n = dropped; n < count; n++)
            {
                double value = blockOut[0][n];
                if (double.IsNaN(value) || double.IsInfinity(value))
                    throw new NonFiniteOutputException($"The simulation diverged near {(frames + n) / (double)options.Rate:F3} s.");
                if (written < output.Length)
                    output[written++] = value;
            }
            frames += count;
        }
        return new RenderResult(output, options.Rate, processor.CappedSteps);
    }

    private static Action Control(SchematicProcessor processor, RenderEvent e)
    {
        try
        {
            if (e.IsPot)
            {
                PotControl pot = processor.GetPot(e.Name);
                if (!(e.Value >= 0 && e.Value <= 1))
                    throw new InputException($"Pot '{e.Name}' position {e.Value} isn't between 0 and 1.");
                return () => pot.Position = e.Value;
            }
            SwitchControl sw = processor.GetSwitch(e.Name);
            if (e.Value < 0 || e.Value >= sw.Positions || e.Value != Math.Floor(e.Value))
                throw new InputException($"Switch '{e.Name}' has positions 0 to {sw.Positions - 1}, not {e.Value}.");
            return () => sw.Position = (int)e.Value;
        }
        catch (ArgumentException ex)
        {
            throw new InputException(ex.Message, ex);
        }
    }
}
