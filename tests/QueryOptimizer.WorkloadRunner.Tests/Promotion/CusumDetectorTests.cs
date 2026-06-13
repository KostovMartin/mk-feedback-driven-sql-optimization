// SPDX-License-Identifier: GPL-3.0-or-later
namespace QueryOptimizer.WorkloadRunner.Tests.Promotion;

using QueryOptimizer.WorkloadRunner;

internal static class CusumDetectorTests
{
    public static void Run()
    {
        StableImprovementsNeverSignal();
        SustainedDropAccumulatesAndSignals();
        StatisticIsClampedAtZero();
        BoundaryEqualToThresholdDoesNotSignal();
        AllowanceAbsorbsSmallDegradation();
    }

    private static void StableImprovementsNeverSignal()
    {
        // mu_ref = 40, k = 1, h = 4: batches at or above mu_ref - k keep S at 0.
        var state = new CusumState(0.0, 0);
        for (var i = 0; i < 20; i++)
        {
            var update = CusumDetector.Update(state, muRefPct: 40.0, batchMedianImprovementPct: 39.5, kPct: 1.0, hPct: 4.0);
            TestAssert.True(!update.Signaled, "Stable batch must not signal.");
            state = update.State;
        }
        TestAssert.Equal(0.0, state.Statistic, precision: 9);
        TestAssert.Equal(20, state.BatchCount);
    }

    private static void SustainedDropAccumulatesAndSignals()
    {
        // Improvement collapses from 40 to 0: the batch adds 40 - 0 - 1 = 39 and signals immediately.
        var first = CusumDetector.Update(new CusumState(0.0, 0), 40.0, 0.0, 1.0, 4.0);
        TestAssert.True(first.Signaled, "Full collapse must signal immediately at h = 4k.");
        TestAssert.Equal(39.0, first.State.Statistic, precision: 9);

        // Mild sustained drop (x_i = mu_ref - 2.5): adds 1.5 per batch; signals on batch 3 (S = 4.5 > 4).
        var state = new CusumState(0.0, 0);
        var signaledAt = 0;
        for (var i = 1; i <= 5 && signaledAt == 0; i++)
        {
            var update = CusumDetector.Update(state, 40.0, 37.5, 1.0, 4.0);
            state = update.State;
            if (update.Signaled)
            {
                signaledAt = i;
            }
        }
        TestAssert.Equal(3, signaledAt);
    }

    private static void StatisticIsClampedAtZero()
    {
        // A better-than-reference batch drives the statistic to the floor, never negative.
        var update = CusumDetector.Update(new CusumState(2.0, 5), 40.0, 50.0, 1.0, 4.0);
        TestAssert.Equal(0.0, update.State.Statistic, precision: 9);
        TestAssert.True(!update.Signaled, "Clamped statistic must not signal.");
    }

    private static void BoundaryEqualToThresholdDoesNotSignal()
    {
        // S_i == h exactly: signal requires S_i > h (strict).
        var update = CusumDetector.Update(new CusumState(0.0, 0), 40.0, 35.0, 1.0, 4.0);
        TestAssert.Equal(4.0, update.State.Statistic, precision: 9);
        TestAssert.True(!update.Signaled, "S equal to h must not signal (strict inequality).");
    }

    private static void AllowanceAbsorbsSmallDegradation()
    {
        // x_i within k of mu_ref never accumulates.
        var state = new CusumState(0.0, 0);
        for (var i = 0; i < 50; i++)
        {
            var update = CusumDetector.Update(state, 40.0, 39.2, 1.0, 4.0);
            TestAssert.True(!update.Signaled, "Within-allowance batch must not signal.");
            state = update.State;
        }
        TestAssert.Equal(0.0, state.Statistic, precision: 9);
    }
}
