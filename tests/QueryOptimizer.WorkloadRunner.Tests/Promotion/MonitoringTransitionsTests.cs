// SPDX-License-Identifier: GPL-3.0-or-later
namespace QueryOptimizer.WorkloadRunner.Tests.Promotion;

using QueryOptimizer.WorkloadRunner;

internal static class MonitoringTransitionsTests
{
    public static void Run()
    {
        MonitorStartRequiresPromoted();
        BatchTransitionDemotesOnlyOnSignal();
        RevalidateRequiresDemoted();
        MonitorOkRequiresMonitored();
        PromotionGuardBlocksNonControlledModes();
    }

    private static void MonitorStartRequiresPromoted()
    {
        TestAssert.Equal("monitored", MonitoringTransitions.MonitorStartStatus("promoted"));
        AssertThrows(() => MonitoringTransitions.MonitorStartStatus("pool"));
        AssertThrows(() => MonitoringTransitions.MonitorStartStatus("demoted"));
    }

    private static void BatchTransitionDemotesOnlyOnSignal()
    {
        TestAssert.Equal("monitored", MonitoringTransitions.NextStatus("monitored", cusumSignaled: false));
        TestAssert.Equal("demoted", MonitoringTransitions.NextStatus("monitored", cusumSignaled: true));
        AssertThrows(() => MonitoringTransitions.NextStatus("promoted", cusumSignaled: true));
        AssertThrows(() => MonitoringTransitions.NextStatus("demoted", cusumSignaled: false));
    }

    private static void RevalidateRequiresDemoted()
    {
        TestAssert.Equal("pool", MonitoringTransitions.RevalidateStatus("demoted"));
        AssertThrows(() => MonitoringTransitions.RevalidateStatus("monitored"));
        AssertThrows(() => MonitoringTransitions.RevalidateStatus("promoted"));
    }

    private static void MonitorOkRequiresMonitored()
    {
        TestAssert.Equal("promoted", MonitoringTransitions.MonitorOkStatus("monitored"));
        AssertThrows(() => MonitoringTransitions.MonitorOkStatus("demoted"));
    }

    private static void PromotionGuardBlocksNonControlledModes()
    {
        ModeGuards.EnsurePromotionAllowed("controlled");
        AssertThrows(() => ModeGuards.EnsurePromotionAllowed("measure-recorded"));
        AssertThrows(() => ModeGuards.EnsurePromotionAllowed("monitor-batch"));
        AssertThrows(() => ModeGuards.EnsurePromotionAllowed("monitor-start"));
    }

    private static void AssertThrows(Action action)
    {
        try
        {
            action();
        }
        catch (InvalidOperationException)
        {
            return;
        }
        throw new InvalidOperationException("Expected an InvalidOperationException.");
    }
}
