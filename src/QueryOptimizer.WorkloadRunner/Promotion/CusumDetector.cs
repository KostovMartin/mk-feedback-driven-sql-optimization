// SPDX-License-Identifier: GPL-3.0-or-later
namespace QueryOptimizer.WorkloadRunner;

/// <summary>
/// One-sided CUSUM over batch median signed paired improvements, per the accompanying
/// manuscript: S_0 = 0; S_i = max(0, S_{i-1} + (mu_ref - x_i - k)); signal when S_i > h.
/// Research-prototype monitoring statistic for the controlled drift experiment.
/// </summary>
internal sealed record CusumState(double Statistic, int BatchCount);

internal sealed record CusumUpdate(CusumState State, bool Signaled);

internal static class CusumDetector
{
    public static CusumUpdate Update(
        CusumState state,
        double muRefPct,
        double batchMedianImprovementPct,
        double kPct,
        double hPct)
    {
        var statistic = Math.Max(0.0, state.Statistic + (muRefPct - batchMedianImprovementPct - kPct));
        return new CusumUpdate(
            new CusumState(statistic, state.BatchCount + 1),
            Signaled: statistic > hPct);
    }
}
