// SPDX-License-Identifier: GPL-3.0-or-later
namespace QueryOptimizer.WorkloadRunner;

/// <summary>
/// Selection over budgeted measurements: among candidates that satisfy the full
/// activation constraint set, pick the argmax of measured median improvement.
/// RuleFirstWouldSelect reproduces the budget-1 allocation for comparison exports.
/// </summary>
internal static class BudgetedSelection
{
    public static BudgetedCandidateOutcome? SelectArgmax(IReadOnlyList<BudgetedCandidateOutcome> outcomes)
    {
        BudgetedCandidateOutcome? best = null;
        foreach (var outcome in outcomes)
        {
            if (!outcome.Evaluation.Promoted)
            {
                continue;
            }

            if (best is null || outcome.Evaluation.ImprovementPct > best.Evaluation.ImprovementPct)
            {
                best = outcome;
            }
        }

        return best;
    }

    public static BudgetedCandidateOutcome? RuleFirstWouldSelect(IReadOnlyList<BudgetedCandidateOutcome> outcomes)
    {
        var first = outcomes.OrderBy(outcome => outcome.AdmissionIndex).FirstOrDefault();
        return first is { Evaluation.Promoted: true } ? first : null;
    }
}
