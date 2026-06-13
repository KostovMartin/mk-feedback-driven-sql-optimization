// SPDX-License-Identifier: GPL-3.0-or-later
namespace QueryOptimizer.WorkloadRunner.Tests.Promotion;

using QueryOptimizer.WorkloadRunner;

internal static class BudgetedSelectionTests
{
    private static readonly Guid RuleId = Guid.Parse("11111111-1111-1111-1111-111111111111");
    private static readonly Guid LlmId = Guid.Parse("22222222-2222-2222-2222-222222222222");

    public static void Run()
    {
        TwoFeasibleSelectsLargerImprovement();
        OneFeasibleWinsRegardlessOfMagnitude();
        ZeroFeasibleSelectsNothing();
        RuleFirstComparatorUsesAdmissionOrder();
    }

    private static void TwoFeasibleSelectsLargerImprovement()
    {
        var outcomes = new[]
        {
            Outcome(RuleId, "rule:implicit_to_explicit_join", 0, promoted: true, improvementPct: 5.0),
            Outcome(LlmId, "llm:qwen", 1, promoted: true, improvementPct: 12.0)
        };
        var winner = BudgetedSelection.SelectArgmax(outcomes);
        TestAssert.NotNull(winner);
        TestAssert.Equal(LlmId, winner!.CandidateId);

        var ruleFirst = BudgetedSelection.RuleFirstWouldSelect(outcomes);
        TestAssert.NotNull(ruleFirst);
        TestAssert.Equal(RuleId, ruleFirst!.CandidateId);
    }

    private static void OneFeasibleWinsRegardlessOfMagnitude()
    {
        var outcomes = new[]
        {
            Outcome(RuleId, "rule:in_to_exists", 0, promoted: false, improvementPct: 40.0),
            Outcome(LlmId, "llm:qwen", 1, promoted: true, improvementPct: 2.5)
        };
        var winner = BudgetedSelection.SelectArgmax(outcomes);
        TestAssert.NotNull(winner);
        TestAssert.Equal(LlmId, winner!.CandidateId);
    }

    private static void ZeroFeasibleSelectsNothing()
    {
        var outcomes = new[]
        {
            Outcome(RuleId, "rule:in_to_exists", 0, promoted: false, improvementPct: 1.0),
            Outcome(LlmId, "llm:qwen", 1, promoted: false, improvementPct: 1.5)
        };
        TestAssert.Null(BudgetedSelection.SelectArgmax(outcomes));
        TestAssert.Null(BudgetedSelection.RuleFirstWouldSelect(outcomes));
    }

    private static void RuleFirstComparatorUsesAdmissionOrder()
    {
        // First admitted candidate infeasible -> rule-first selects nothing even though
        // the second is feasible (budget-1 would have spent the slot on the first).
        var outcomes = new[]
        {
            Outcome(RuleId, "rule:in_to_exists", 0, promoted: false, improvementPct: 0.5),
            Outcome(LlmId, "llm:qwen", 1, promoted: true, improvementPct: 9.0)
        };
        TestAssert.Null(BudgetedSelection.RuleFirstWouldSelect(outcomes));
    }

    private static BudgetedCandidateOutcome Outcome(
        Guid id, string sourceDetail, int admissionIndex, bool promoted, double improvementPct)
    {
        var evaluation = new PromotionEvaluation(
            Promoted: promoted,
            Reason: promoted ? "paired_statistical_evidence" : "improvement_below_threshold",
            PairCount: 30,
            BaselineMedianMs: 100,
            CandidateMedianMs: 100 - improvementPct,
            ImprovementPct: improvementPct,
            PValue: promoted ? 0.001 : 0.5,
            StabilityCoefficientOfVariation: 0.1,
            Alpha: 0.05,
            MinimumImprovementPct: 2.0,
            MaxCoefficientOfVariation: 0.3);
        return new BudgetedCandidateOutcome(id, sourceDetail, admissionIndex, evaluation);
    }
}
