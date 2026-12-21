namespace QueryOptimizer.WorkloadRunner;

internal sealed record QueryMeasurement(
    double[] ExecutionTimesMs,
    double MeanExecutionTime,
    double MedianExecutionTime,
    double P75ExecutionTime,
    double P95ExecutionTime,
    int RowsReturned,
    double? PlanningTimeMs,
    string? PlanJson,
    string? PlanAnalysisJson,
    long? RowsScanned,
    long? SharedHitBlocks,
    long? SharedReadBlocks,
    long? TempWrittenBlocks);

internal sealed record QueryPlanMeasurement(
    double? PlanningTimeMs,
    double? ExecutionTimeMs,
    string PlanJson,
    string PlanAnalysisJson,
    long? RowsScanned,
    long? SharedHitBlocks,
    long? SharedReadBlocks,
    long? TempWrittenBlocks);

internal sealed class PlanStats
{
    public List<string> NodeTypes { get; } = [];

    public List<string> JoinTypes { get; } = [];

    public List<string> ScanTypes { get; } = [];

    public long RowsScanned { get; set; }

    public long SharedHitBlocks { get; set; }

    public long SharedReadBlocks { get; set; }

    public long TempWrittenBlocks { get; set; }

    public bool HasSeqScan { get; set; }

    public bool HasHashJoin { get; set; }

    public bool HasNestedLoop { get; set; }

    public bool HasMergeJoin { get; set; }

    public bool HasSort { get; set; }

    public bool HasMaterialize { get; set; }
}

internal sealed record BenchmarkPair(
    string ParameterSetId,
    double BaselineMeanMs,
    double BaselineMs,
    double BaselineP75Ms,
    double BaselineP95Ms,
    double CandidateMeanMs,
    double CandidateMs,
    double CandidateP75Ms,
    double CandidateP95Ms,
    int RowsReturned,
    double SignedImprovementPct);

internal sealed record PromotionEvaluation(
    bool Promoted,
    string Reason,
    int PairCount,
    double BaselineMedianMs,
    double CandidateMedianMs,
    double ImprovementPct,
    double? PValue,
    double StabilityCoefficientOfVariation,
    double Alpha,
    double MinimumImprovementPct,
    double MaxCoefficientOfVariation);

internal sealed record ValidatedCandidate(
    Guid CandidateId,
    string SqlText,
    string SourceDetail);

internal sealed record CandidatePreflightResult(
    bool Passed,
    string? FailedRole,
    string? ParameterSetId,
    string? ErrorMessage,
    string? ErrorDetail,
    IReadOnlyList<string> ParameterSetIdsChecked)
{
    public static CandidatePreflightResult Succeeded(IReadOnlyList<string> parameterSetIdsChecked)
    {
        return new CandidatePreflightResult(Passed: true, null, null, null, null, parameterSetIdsChecked);
    }

    public static CandidatePreflightResult Failed(string failedRole, string parameterSetId, string errorMessage, string errorDetail, IReadOnlyList<string> parameterSetIdsChecked)
    {
        return new CandidatePreflightResult(Passed: false, failedRole, parameterSetId, errorMessage, errorDetail, parameterSetIdsChecked);
    }
}

internal sealed record BackgroundOptimizerSummary(
    string Strategy,
    int RoundsRequested,
    int RoundsExecuted,
    Guid SelectedCandidateId,
    string SelectionReason,
    double? SelectionScore,
    int CandidatePoolSize,
    int EvaluationPairs);

internal sealed record BackgroundOptimizerResult(
    Guid SelectedCandidateId,
    string SelectedCandidateSql,
    string SelectedCandidateSourceDetail,
    IReadOnlyList<BenchmarkPair> LatestBenchmarkPairs,
    IReadOnlyList<BenchmarkPair> EvaluationBenchmarkPairs,
    PromotionEvaluation PromotionEvaluation,
    BackgroundOptimizerSummary Summary,
    BudgetedMeasurementSummary? BudgetedSummary = null);

internal sealed record BudgetedCandidateOutcome(
    Guid CandidateId,
    string SourceDetail,
    int AdmissionIndex,
    PromotionEvaluation Evaluation);

internal sealed record BudgetedMeasurementSummary(
    IReadOnlyList<BudgetedCandidateOutcome> Candidates,
    Guid? ArgmaxCandidateId,
    Guid? RuleFirstCandidateId,
    bool SelectionMatchesRuleFirst);

internal sealed record WorkloadCaseResult(
    string Status,
    string Outcome,
    string? FailureStage,
    string? FailureReason,
    string? FailureDetail,
    string? TemplateFingerprint,
    Guid? InvocationId,
    Guid? CandidateId,
    int SearchParameterSetCount,
    int HeldOutParameterSetCount,
    int CandidatesGenerated,
    int CandidatesReturned,
    int CandidatesRejected,
    int CandidatesAfterDedup,
    int CandidatesAfterSafety,
    bool? EquivalencePassed,
    int BenchmarkPairs,
    int HeldOutBenchmarkPairs,
    double? BaselineMedianMs,
    double? CandidateMedianMs,
    double? ImprovementPct,
    DateTimeOffset StartedAt,
    DateTimeOffset CompletedAt,
    string DetailsJson);
