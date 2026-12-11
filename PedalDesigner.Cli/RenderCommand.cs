using System.Globalization;
using System.Runtime.InteropServices;
using System.Text.Json.Nodes;
using PedalDesigner.Core;

namespace PedalDesigner.Cli;

/// <summary>
/// <c>pd render &lt;schematic&gt; --in &lt;f64le&gt; --out &lt;f64le&gt; [--pot name=v]... [--switch name=i]...
/// [--pot-at seconds:name=v]... [--switch-at seconds:name=i]... [--pot-ramp ms] [--rate R] [--oversample N]</c>
/// Input and output are raw little-endian float64, one channel, at R Hz (48000 by default).
/// </summary>
internal static class RenderCommand
{
    private const string UsageText = "pd render <schematic> --in <f64le> --out <f64le> [--pot name=v]... [--switch name=i]... " +
        "[--pot-at seconds:name=v]... [--switch-at seconds:name=i]... [--pot-ramp ms] [--rate R] [--oversample N]";

    public static int Run(string[] args)
    {
        var line = new CommandLine(args,
            new[] { "--in", "--out", "--pot", "--switch", "--pot-at", "--switch-at", "--pot-ramp", "--rate", "--oversample", "--dc-out" });
        line.ExpectPositional(1, UsageText);
        string schematic = line.Positional[0];
        string inPath = line.Required("--in"), outPath = line.Required("--out");

        var pots = new Dictionary<string, double>(StringComparer.OrdinalIgnoreCase);
        foreach (string setting in line.All("--pot"))
        {
            (string name, string value) = SplitLast(setting, '=', "--pot", "<name>=<position>");
            pots[name] = ParseNumber(value, "--pot", setting);
        }
        var switches = new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);
        foreach (string setting in line.All("--switch"))
        {
            (string name, string value) = SplitLast(setting, '=', "--switch", "<name>=<position>");
            switches[name] = ParseInt(value, "--switch", setting);
        }
        var events = new List<RenderEvent>();
        foreach (string setting in line.All("--pot-at"))
        {
            (double seconds, string name, string value) = ParseTimed(setting, "--pot-at");
            events.Add(new RenderEvent(seconds, true, name, ParseNumber(value, "--pot-at", setting)));
        }
        foreach (string setting in line.All("--switch-at"))
        {
            (double seconds, string name, string value) = ParseTimed(setting, "--switch-at");
            events.Add(new RenderEvent(seconds, false, name, ParseInt(value, "--switch-at", setting)));
        }
        double ramp = line.Double("--pot-ramp", 0);
        if (ramp < 0)
            throw new UsageException("--pot-ramp expects a number of milliseconds that isn't negative.");
        int rate = line.Int("--rate", 48000);
        int oversample = line.Int("--oversample", 8);
        if (rate < 1 || oversample < 1)
            throw new UsageException("--rate and --oversample must be positive.");
        if (line.Value("--dc-out") != null)
            throw new UsageException("--dc-out is not implemented yet.");

        double[] input = ReadSamples(inPath);
        RenderResult result = Render.Run(schematic, input, new RenderOptions
        {
            Rate = rate,
            Oversample = oversample,
            PotRampMilliseconds = ramp,
            Pots = pots,
            Switches = switches,
            Events = events,
        });
        WriteSamples(outPath, result.Output);
        return Output.Json(new JsonObject
        {
            ["samples"] = result.Output.Length,
            ["sample_rate"] = result.SampleRate,
            ["capped_steps"] = result.CappedSteps,
        });
    }

    private static double[] ReadSamples(string path)
    {
        byte[] bytes;
        try
        {
            bytes = File.ReadAllBytes(path);
        }
        catch (Exception ex) when (ex is IOException or UnauthorizedAccessException or ArgumentException)
        {
            throw new InputException($"Can't read the input '{path}': {ex.Message}", ex);
        }
        if (bytes.Length % sizeof(double) != 0)
            throw new InputException($"The input '{path}' is not whole float64 samples ({bytes.Length} bytes).");
        if (!BitConverter.IsLittleEndian)
            throw new InvalidOperationException("Raw float64 files are little-endian; this machine is not.");
        double[] samples = MemoryMarshal.Cast<byte, double>(bytes).ToArray();
        for (int i = 0; i < samples.Length; i++)
            if (!double.IsFinite(samples[i]))
                throw new InputException($"The input '{path}' holds a non-finite sample at {i}.");
        return samples;
    }

    private static void WriteSamples(string path, double[] samples)
    {
        try
        {
            File.WriteAllBytes(path, MemoryMarshal.AsBytes(samples.AsSpan()).ToArray());
        }
        catch (Exception ex) when (ex is IOException or UnauthorizedAccessException or ArgumentException)
        {
            throw new InputException($"Can't write the output '{path}': {ex.Message}", ex);
        }
    }

    private static (string, string) SplitLast(string text, char separator, string option, string form)
    {
        int at = text.LastIndexOf(separator);
        if (at <= 0)
            throw new UsageException($"Expected {option} {form}, not '{text}'.");
        return (text[..at], text[(at + 1)..]);
    }

    private static (double Seconds, string Name, string Value) ParseTimed(string text, string option)
    {
        int colon = text.IndexOf(':'), equals = text.LastIndexOf('=');
        if (colon <= 0 || equals <= colon + 1)
            throw new UsageException($"Expected {option} <seconds>:<name>=<position>, not '{text}'.");
        double seconds = ParseNumber(text[..colon], option, text);
        if (seconds < 0)
            throw new UsageException($"Expected {option} <seconds>:<name>=<position> with a time that isn't negative, not '{text}'.");
        return (seconds, text[(colon + 1)..equals], text[(equals + 1)..]);
    }

    private static double ParseNumber(string text, string option, string whole) =>
        double.TryParse(text, NumberStyles.Float, CultureInfo.InvariantCulture, out double v) && double.IsFinite(v)
            ? v : throw new UsageException($"{option} has a value that isn't a number: '{whole}'.");

    private static int ParseInt(string text, string option, string whole) =>
        int.TryParse(text, NumberStyles.Integer, CultureInfo.InvariantCulture, out int v)
            ? v : throw new UsageException($"{option} has a value that isn't a whole number: '{whole}'.");
}
