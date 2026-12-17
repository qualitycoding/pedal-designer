using System.Globalization;
using System.Xml.Linq;

namespace PedalDesigner.Core;

/// <summary>
/// The cost checks of pre-flight (plan/DECISIONS.md D-008 "Cost warning", AA-39, PM4-08): a two-second bench of the design with
/// every control held at its schematic position, one second of warm-up and one measured, run only when no other pre-flight error
/// was found and no simulation is playing. It adds <c>OVER_BUDGET</c> and <c>NEWTON_CAPPED</c> warnings, a <c>BENCH_FAILED</c>
/// error when the bench cannot run the design, and <c>BENCH_SKIPPED</c> when it is not run.
/// </summary>
public static class PreflightBench
{
    /// <summary>A-016: a quarter of one core at 48 kHz, in microseconds per output sample (0.25 / 48000 s).</summary>
    public const double BudgetMicrosecondsPerSample = 0.25e6 / 48000;

    /// <summary>The share of oversampled steps that may hit the Newton iteration cap in the measured second.</summary>
    public const double CappedShare = 0.001;

    public const int Rate = 48000;
    public const int Block = 128;
    public const int Oversample = 8;

    /// <summary>The warnings a bench result earns: <c>NEWTON_CAPPED</c> when more than 0.1 % of the oversampled steps of the
    /// measured second hit the iteration cap, and <c>OVER_BUDGET</c> when the mean cost per sample is above the budget.</summary>
    public static IReadOnlyList<PreflightProblem> Judge(BenchResult result)
    {
        var found = new List<PreflightProblem>();
        long steps = result.Blocks * Block * (long)Oversample;
        if (result.MeasuredCappedSteps > CappedShare * steps)
            found.Add(new PreflightProblem("NEWTON_CAPPED",
                $"The solver hit its iteration limit on {result.MeasuredCappedSteps} of {steps} steps in the measured second "
                + $"({100.0 * result.MeasuredCappedSteps / steps:0.##} %). The sound may be inaccurate where the circuit is pushed hard.",
                Array.Empty<string>()));
        if (result.MeanMicrosecondsPerSample > BudgetMicrosecondsPerSample)
            found.Add(new PreflightProblem("OVER_BUDGET",
                $"This design needs {result.MeanMicrosecondsPerSample.ToString("0.00", CultureInfo.InvariantCulture)} µs per sample here, "
                + $"over the {BudgetMicrosecondsPerSample.ToString("0.00", CultureInfo.InvariantCulture)} µs that a quarter of one core allows at 48 kHz. "
                + "A plug-in made from it may stutter live and in a DAW.",
                Array.Empty<string>()));
        return found;
    }

    public static PreflightResult Apply(PreflightResult found, XElement schematic, bool simulationPlaying)
    {
        var errors = found.Errors.ToList();
        var warnings = found.Warnings.ToList();
        if (errors.Count > 0 || simulationPlaying)
        {
            warnings.Add(new PreflightProblem("BENCH_SKIPPED",
                errors.Count > 0
                    ? "The cost check was not run because the circuit has errors; fix them and check again."
                    : "The cost check was not run because a simulation is playing; stop it and check again.",
                Array.Empty<string>()));
            return new PreflightResult(errors, warnings);
        }

        string path = Path.Combine(Path.GetTempPath(), "pd-preflight-" + Guid.NewGuid().ToString("N") + ".schx");
        try
        {
            new XDocument(schematic).Save(path);
            BenchResult result = Bench.Run(path, 2, Block, potSweep: false, Rate);
            warnings.AddRange(Judge(result));
        }
        catch (Exception ex)
        {
            errors.Add(new PreflightProblem("BENCH_FAILED",
                "Running the circuit for the cost check failed: " + ex.Message, Array.Empty<string>()));
        }
        finally
        {
            try { File.Delete(path); } catch (IOException) { } catch (UnauthorizedAccessException) { }
        }
        return new PreflightResult(errors, warnings);
    }
}
