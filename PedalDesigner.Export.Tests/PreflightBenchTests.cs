using PedalDesigner.Core;
using Xunit;

namespace PedalDesigner.Export.Tests;

/// <summary>The thresholds of the pre-flight cost checks (plan/DECISIONS.md D-008 "Cost warning", AA-39, PM4-08), on constructed
/// bench results: the real circuits of the fixtures do not reach the Newton cap often enough in the measured second to show the
/// capped-steps threshold (DEV-010).</summary>
public class PreflightBenchTests
{
    private const long MeasuredBlocks = 375;
    private const long Steps = MeasuredBlocks * 128 * 8; // 384000: one measured second at 48 kHz, 8x

    private static BenchResult Result(double microseconds, long capped) =>
        new(microseconds, 0, 0.1, MeasuredBlocks, 375, capped, capped);

    private static string[] Codes(BenchResult result) => PreflightBench.Judge(result).Select(p => p.Code).ToArray();

    [Fact]
    public void More_than_a_thousandth_of_the_steps_capped_gives_NEWTON_CAPPED()
    {
        Assert.Contains("NEWTON_CAPPED", Codes(Result(1.0, Steps / 1000 + 1)));
    }

    [Fact]
    public void Exactly_a_thousandth_of_the_steps_capped_gives_no_warning()
    {
        Assert.Empty(Codes(Result(1.0, Steps / 1000)));
    }

    [Fact]
    public void A_mean_above_the_budget_gives_OVER_BUDGET_and_one_at_it_does_not()
    {
        Assert.Contains("OVER_BUDGET", Codes(Result(PreflightBench.BudgetMicrosecondsPerSample + 0.001, 0)));
        Assert.DoesNotContain("OVER_BUDGET", Codes(Result(PreflightBench.BudgetMicrosecondsPerSample, 0)));
    }

    [Fact]
    public void The_budget_is_a_quarter_of_one_core_at_48_kHz()
    {
        Assert.Equal(5.2083, PreflightBench.BudgetMicrosecondsPerSample, 4);
    }
}
