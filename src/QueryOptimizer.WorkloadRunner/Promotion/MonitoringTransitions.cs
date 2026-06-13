// SPDX-License-Identifier: GPL-3.0-or-later
namespace QueryOptimizer.WorkloadRunner;

/// <summary>
/// Guarded promotion-status transitions for the post-activation monitoring loop.
/// State moves only on evidence events; every other request throws.
/// </summary>
internal static class MonitoringTransitions
{
    public static string MonitorStartStatus(string currentPromotionStatus)
    {
        return currentPromotionStatus == "promoted"
            ? "monitored"
            : throw new InvalidOperationException(
                $"Monitoring can only start from 'promoted', got '{currentPromotionStatus}'.");
    }

    public static string NextStatus(string currentPromotionStatus, bool cusumSignaled)
    {
        if (currentPromotionStatus != "monitored")
        {
            throw new InvalidOperationException(
                $"Re-measurement requires status 'monitored', got '{currentPromotionStatus}'.");
        }

        return cusumSignaled ? "demoted" : "monitored";
    }

    public static string MonitorOkStatus(string currentPromotionStatus)
    {
        return currentPromotionStatus == "monitored"
            ? "promoted"
            : throw new InvalidOperationException(
                $"monitor_ok requires status 'monitored', got '{currentPromotionStatus}'.");
    }

    public static string RevalidateStatus(string currentPromotionStatus)
    {
        return currentPromotionStatus == "demoted"
            ? "pool"
            : throw new InvalidOperationException(
                $"Revalidate requires status 'demoted', got '{currentPromotionStatus}'.");
    }
}

internal static class ModeGuards
{
    public static bool AllowsPromotion(string runnerMode)
    {
        return string.Equals(runnerMode, "controlled", StringComparison.OrdinalIgnoreCase);
    }

    public static void EnsurePromotionAllowed(string runnerMode)
    {
        if (!AllowsPromotion(runnerMode))
        {
            throw new InvalidOperationException(
                $"Promotion is not permitted in runner mode '{runnerMode}'.");
        }
    }
}
