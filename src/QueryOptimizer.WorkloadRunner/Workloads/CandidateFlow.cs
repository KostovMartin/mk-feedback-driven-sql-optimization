using System.Data.Common;
using System.Globalization;
using System.Net.Http.Json;
using System.Text.Json;
using System.Text.RegularExpressions;
using Npgsql;
using QueryOptimizer.WorkloadRunner.Bandits;

namespace QueryOptimizer.WorkloadRunner;

internal sealed partial class ControlledWorkloadRunner
{
    private static bool IsBaselineOnly(WorkloadItem workloadItem)
    {
        return string.Equals(
            workloadItem.ExpectedCandidateSourceDetail,
            BaselineOnlyCandidateSourceDetail,
            StringComparison.OrdinalIgnoreCase);
    }

    private static IReadOnlyList<CandidateDto> SelectCandidateIntake(
        GenerateCandidatesResponse generation,
        WorkloadItem workloadItem)
    {
        if (string.Equals(
                workloadItem.ExpectedCandidateSourceDetail,
                CandidatePoolSourceDetail,
                StringComparison.OrdinalIgnoreCase))
        {
            return generation.Candidates.ToArray();
        }

        if (string.Equals(
                workloadItem.ExpectedCandidateSourceDetail,
                FirstLlmCandidateSourceDetail,
                StringComparison.OrdinalIgnoreCase))
        {
            return generation.Candidates
                .Where(candidate => string.Equals(candidate.SourceType, "llm", StringComparison.OrdinalIgnoreCase))
                .ToArray();
        }

        if (string.Equals(
                workloadItem.ExpectedCandidateSourceDetail,
                FirstRuleCandidateSourceDetail,
                StringComparison.OrdinalIgnoreCase))
        {
            return generation.Candidates
                .Where(candidate => string.Equals(candidate.SourceType, "rule", StringComparison.OrdinalIgnoreCase))
                .ToArray();
        }

        return generation.Candidates
            .Where(candidate => string.Equals(
                candidate.SourceDetail,
                workloadItem.ExpectedCandidateSourceDetail,
                StringComparison.Ordinal))
            .ToArray();
    }

    private static object CreateGenerationDetails(GenerateCandidatesResponse generation)
    {
        return new
        {
            model_runtime = generation.ModelRuntime,
            stats = generation.Stats,
            returned = generation.Candidates.Select(candidate => candidate.SourceDetail).ToArray(),
            rejected = generation.Rejected.Select(candidate => new
            {
                candidate.SourceType,
                candidate.RejectionReason,
                candidate.RejectionLayer,
                sql_text = TruncateForLog(candidate.SqlText, maxLength: 500)
            }).ToArray()
        };
    }

    private static string DescribeGenerationFailure(GenerateCandidatesResponse generation)
    {
        var returned = generation.Candidates.Count > 0
            ? string.Join(", ", generation.Candidates.Select(item => item.SourceDetail))
            : "none";
        var rejected = generation.Rejected.Count > 0
            ? string.Join(
                "; ",
                generation.Rejected.Take(5).Select(item =>
                    $"{item.SourceType}:{item.RejectionReason}: {TruncateForLog(item.SqlText)}"))
            : "none";

        return string.Create(
            CultureInfo.InvariantCulture,
            $"returned [{returned}], rejected [{rejected}], stats(rule_raw={generation.Stats.RuleCandidatesRaw}, llm_raw={generation.Stats.LlmCandidatesRaw}, returned={generation.Stats.Returned}, rejected={generation.Stats.Rejected}, after_dedup={generation.Stats.AfterDedup}, after_structural_validation={generation.Stats.AfterStructuralValidation})");
    }

    private static string TruncateForLog(string value, int maxLength = 160)
    {
        var normalized = Regex.Replace(value, @"\s+", " ").Trim();
        if (string.IsNullOrWhiteSpace(normalized))
        {
            return "(empty)";
        }

        return normalized.Length <= maxLength
            ? normalized
            : normalized[..maxLength] + "...";
    }

    private async Task<IReadOnlyList<ParameterSet>> LoadParameterSetsAsync(
        string parameterFile,
        string role,
        CancellationToken cancellationToken)
    {
        var path = Path.Combine(_options.ParametersPath, parameterFile);
        await using var stream = File.OpenRead(path);
        var parameterSets = await JsonSerializer.DeserializeAsync<List<ParameterSet>>(stream, JsonOptions, cancellationToken);
        return parameterSets is { Count: > 0 }
            ? parameterSets
            : throw new InvalidOperationException($"No {role} parameter sets found in {path}.");
    }

    private static IReadOnlyList<ParameterSet> SelectValidationParameterSets(
        IReadOnlyList<ParameterSet> searchParameterSets,
        RunnerOptions options)
    {
        if (options.ValidationParameterSetLimit <= 0 ||
            searchParameterSets.Count <= options.ValidationParameterSetLimit)
        {
            return searchParameterSets;
        }

        return searchParameterSets.Take(options.ValidationParameterSetLimit).ToArray();
    }

    private List<SeededCandidateEntry>? _seededCandidates;

    private IReadOnlyList<SeededCandidateEntry> LoadSeededCandidates()
    {
        if (_seededCandidates is not null)
        {
            return _seededCandidates;
        }

        if (string.IsNullOrWhiteSpace(_options.SeededCandidatesFile))
        {
            _seededCandidates = [];
            return _seededCandidates;
        }

        using var stream = File.OpenRead(_options.SeededCandidatesFile);
        _seededCandidates = JsonSerializer.Deserialize<List<SeededCandidateEntry>>(stream, JsonOptions)
            ?? throw new InvalidOperationException($"No seeded candidates found in {_options.SeededCandidatesFile}.");
        return _seededCandidates;
    }

    // When a seed file supplies candidates for this query, wrap them as structurally
    // validated candidates via the rewrite service and return them in place of generated
    // candidates. Returns null when no seeded candidate matches, so the caller falls back
    // to rule/LLM generation. Equivalence validation, benchmarking, and promotion downstream
    // are unchanged: seeded candidates earn activation on real measured evidence.
    private async Task<GenerateCandidatesResponse?> TryBuildSeededGenerationAsync(
        string normalizedSql,
        WorkloadItem workloadItem,
        CancellationToken cancellationToken)
    {
        var matches = LoadSeededCandidates()
            .Where(entry => string.Equals(entry.QueryFile, workloadItem.QueryFile, StringComparison.Ordinal))
            .ToArray();
        if (matches.Length == 0)
        {
            return null;
        }

        var candidates = new List<CandidateDto>();
        foreach (var entry in matches)
        {
            var candidate = await PostJsonAsync<CandidateDto>(
                "build-candidate",
                new
                {
                    original_sql = normalizedSql,
                    candidate_sql = entry.CandidateSql,
                    source_type = string.IsNullOrWhiteSpace(entry.SourceType) ? "seeded" : entry.SourceType,
                    source_detail = string.IsNullOrWhiteSpace(entry.SourceDetail) ? "seeded:candidate" : entry.SourceDetail,
                    applied_rules = Array.Empty<string>()
                },
                cancellationToken);
            candidates.Add(candidate);
        }

        Console.WriteLine($"Seeded generation supplied {candidates.Count} candidate(s) for {workloadItem.WorkloadLabel}.");
        return new GenerateCandidatesResponse
        {
            ModelRuntime = new ModelRuntimeDto { LlmEnabled = false },
            Candidates = candidates,
            Rejected = [],
            Stats = new GenerationStats
            {
                RuleCandidatesRaw = candidates.Count,
                AfterDedup = candidates.Count,
                AfterStructuralValidation = candidates.Count,
                Returned = candidates.Count
            }
        };
    }

    private async Task<GenerateCandidatesResponse> GenerateCandidatesAsync(
        Guid invocationId,
        string templateFingerprint,
        string normalizedSql,
        SchemaContextPayload schemaContext,
        CancellationToken cancellationToken)
    {
        return await PostJsonAsync<GenerateCandidatesResponse>(
            "generate-candidates",
            new
            {
                request_id = Guid.NewGuid(),
                invocation_id = invocationId,
                template_fingerprint = templateFingerprint,
                normalized_sql = normalizedSql,
                baseline_plan = new { },
                schema_context = schemaContext,
                config = new
                {
                    model = _options.DefaultModel,
                    model_provider = _options.ModelProvider,
                    temperature = _options.Temperature,
                    max_llm_candidates = _options.MaxLlmCandidates,
                    max_rule_candidates = 50,
                    max_rewrite_depth = 1,
                    timeout_seconds = _options.ModelTimeoutSeconds,
                    allowed_rule_families = _options.AllowedRuleFamilies,
                    enable_llm = _options.EnableLlm,
                    enable_rules = _options.EnableRules
                }
            },
            cancellationToken);
    }

    private async Task<EquivalenceResponse> ValidateEquivalenceAsync(
        Guid candidateId,
        string originalSql,
        string candidateSql,
        IReadOnlyList<ParameterSet> parameterSets,
        SchemaContextPayload? schemaContext,
        IReadOnlyList<object> parameterSignature,
        CancellationToken cancellationToken)
    {
        return await PostJsonAsync<EquivalenceResponse>(
            "validate-equivalence",
            new
            {
                request_id = Guid.NewGuid(),
                candidate_id = candidateId,
                original_sql = originalSql,
                candidate_sql = candidateSql,
                parameter_sets = parameterSets,
                schema_context = _options.AdversarialGateEnabled ? schemaContext : null,
                parameter_signature = parameterSignature,
                config = new
                {
                    comparison_method = "full_comparison",
                    max_rows_full_compare = _options.EquivalenceMaxRowsFullCompare,
                    float_epsilon = 1e-9,
                    timeout_ms = _options.EquivalenceTimeoutMs,
                    adversarial = new
                    {
                        enabled = _options.AdversarialGateEnabled,
                        instance_budget = _options.AdversarialGateInstanceBudget,
                        seed = _options.AdversarialGateSeed
                    }
                }
            },
            cancellationToken);
    }

    private async Task<T> PostJsonAsync<T>(string relativeUrl, object request, CancellationToken cancellationToken)
    {
        using var response = await _httpClient.PostAsJsonAsync(relativeUrl, request, JsonOptions, cancellationToken);
        var body = await response.Content.ReadAsStringAsync(cancellationToken);
        if (!response.IsSuccessStatusCode)
        {
            throw new InvalidOperationException($"{relativeUrl} failed with {(int)response.StatusCode}: {body}");
        }

        return JsonSerializer.Deserialize<T>(body, JsonOptions)
            ?? throw new InvalidOperationException($"{relativeUrl} returned an empty or invalid response.");
    }

    private async Task<CandidatePreflightResult> PreflightCandidateSqlAsync(
        DbConnection connection,
        string baselineSql,
        string candidateSql,
        IReadOnlyList<ParameterSet> parameterSets,
        CancellationToken cancellationToken)
    {
        var checkedParameterSetIds = new List<string>();

        foreach (var parameterSet in parameterSets)
        {
            try
            {
                await PreflightSqlAsync(connection, baselineSql, parameterSet, cancellationToken);
            }
            catch (Exception ex) when (ex is not OperationCanceledException)
            {
                return CandidatePreflightResult.Failed(
                    "baseline",
                    parameterSet.ParameterSetId,
                    ex.Message,
                    ex.ToString(),
                    checkedParameterSetIds);
            }

            try
            {
                await PreflightSqlAsync(connection, candidateSql, parameterSet, cancellationToken);
            }
            catch (Exception ex) when (ex is not OperationCanceledException)
            {
                return CandidatePreflightResult.Failed(
                    "candidate",
                    parameterSet.ParameterSetId,
                    ex.Message,
                    ex.ToString(),
                    checkedParameterSetIds);
            }

            checkedParameterSetIds.Add(parameterSet.ParameterSetId);
        }

        return CandidatePreflightResult.Succeeded(checkedParameterSetIds);
    }

    private async Task PreflightSqlAsync(
        DbConnection connection,
        string sql,
        ParameterSet parameterSet,
        CancellationToken cancellationToken)
    {
        await using var command = connection.CreateCommand();
        var explainTarget = TargetSql.Rewrite(_options.TargetEngine, NormalizeSql(sql).TrimEnd(';'));
        command.CommandText = $"EXPLAIN {explainTarget}";
        command.CommandTimeout = Math.Max(1, (int)Math.Ceiling(_options.EquivalenceTimeoutMs / 1000.0));
        if (TargetSql.IsDuckDb(_options.TargetEngine))
        {
            BindDuckDbParameters(command, parameterSet);
        }
        else
        {
            BindParameters((NpgsqlCommand)command, parameterSet);
        }

        await using var reader = await command.ExecuteReaderAsync(cancellationToken);
        while (await reader.ReadAsync(cancellationToken))
        {
            // Drain EXPLAIN output so provider errors surface before benchmarking starts.
        }
    }

    private async Task<BackgroundOptimizerResult> RunBackgroundOptimizerAsync(
        NpgsqlConnection metadataConnection,
        DbConnection targetConnection,
        string templateFingerprint,
        string baselineSql,
        IReadOnlyList<ParameterSet> searchParameterSets,
        WorkloadItem workloadItem,
        CancellationToken cancellationToken)
    {
        if (_options.MeasurementBudgetPerTemplate > 1)
        {
            return await RunBudgetedMeasurementAsync(
                metadataConnection,
                targetConnection,
                templateFingerprint,
                baselineSql,
                searchParameterSets,
                workloadItem,
                cancellationToken);
        }

        var options = CreateBanditOptions(_options);
        var policy = new BanditPolicy(new Random(_options.BanditRandomSeed));
        var rounds = Math.Max(1, _options.BackgroundOptimizerRounds);
        var benchmarkParameterSets = searchParameterSets
            .Take(Math.Max(1, _options.BackgroundOptimizerParameterLimit))
            .ToArray();

        if (benchmarkParameterSets.Length == 0)
        {
            throw new InvalidOperationException("Background optimizer requires at least one search parameter set.");
        }

        Guid? selectedCandidateId = null;
        string? selectedCandidateSql = null;
        string? selectedCandidateSourceDetail = null;
        BanditSelection? lastSelection = null;
        IReadOnlyList<BenchmarkPair> latestPairs = [];
        IReadOnlyList<BenchmarkPair> evaluationPairs = [];
        PromotionEvaluation? promotionEvaluation = null;
        var roundsExecuted = 0;
        var candidatePoolSize = 0;

        for (var round = 0; round < rounds; round++)
        {
            await EnsureBanditStateRowsAsync(metadataConnection, templateFingerprint, _options.BanditStrategy, cancellationToken);
            var arms = await LoadBanditArmsAsync(metadataConnection, templateFingerprint, cancellationToken);
            candidatePoolSize = arms.Count;
            if (arms.Count == 0)
            {
                throw new InvalidOperationException($"Template {templateFingerprint} has no validated candidates to benchmark.");
            }

            var selection = policy.SelectCandidate(arms, options);
            var selectedArm = arms.Single(arm =>
                string.Equals(arm.CandidateId.ToString(), selection.CandidateId.ToString(), StringComparison.Ordinal));
            var selectedGuid = Guid.Parse(selection.CandidateId.ToString());

            Console.WriteLine(
                FormattableString.Invariant(
                    $"Background optimizer selected candidate {selectedGuid} using {_options.BanditStrategy} ({selection.Reason}, score={FormatNullable(selection.Score)})."));

            latestPairs = await RunPairedBenchmarksAsync(
                metadataConnection,
                targetConnection,
                templateFingerprint,
                selectedGuid,
                selectedArm.SourceDetail,
                baselineSql,
                selectedArm.SqlText,
                benchmarkParameterSets,
                benchmarkPhase: "search",
                workloadItem,
                parameterFile: workloadItem.ParameterFile,
                cancellationToken);

            await UpdateBanditStateAsync(metadataConnection, selectedArm, latestPairs, options, cancellationToken);
            evaluationPairs = await LoadSearchBenchmarkPairsAsync(
                metadataConnection,
                templateFingerprint,
                selectedGuid,
                cancellationToken);
            promotionEvaluation = PromotionEvaluator.Evaluate(evaluationPairs, _options);
            selectedCandidateId = selectedGuid;
            selectedCandidateSql = selectedArm.SqlText;
            selectedCandidateSourceDetail = selectedArm.SourceDetail;
            lastSelection = selection;
            roundsExecuted++;

            if (promotionEvaluation.Promoted)
            {
                break;
            }
        }

        if (!selectedCandidateId.HasValue ||
            selectedCandidateSql is null ||
            selectedCandidateSourceDetail is null ||
            lastSelection is null ||
            promotionEvaluation is null)
        {
            throw new InvalidOperationException("Background optimizer did not execute a benchmark round.");
        }

        return new BackgroundOptimizerResult(
            selectedCandidateId.Value,
            selectedCandidateSql,
            selectedCandidateSourceDetail,
            latestPairs,
            evaluationPairs,
            promotionEvaluation,
            new BackgroundOptimizerSummary(
                _options.BanditStrategy,
                rounds,
                roundsExecuted,
                selectedCandidateId.Value,
                lastSelection.Reason.ToString(),
                lastSelection.Score,
                candidatePoolSize,
                evaluationPairs.Count));
    }

    private async Task<BackgroundOptimizerResult> RunBudgetedMeasurementAsync(
        NpgsqlConnection metadataConnection,
        DbConnection targetConnection,
        string templateFingerprint,
        string baselineSql,
        IReadOnlyList<ParameterSet> searchParameterSets,
        WorkloadItem workloadItem,
        CancellationToken cancellationToken)
    {
        var options = CreateBanditOptions(_options);
        var benchmarkParameterSets = searchParameterSets
            .Take(Math.Max(1, _options.BackgroundOptimizerParameterLimit))
            .ToArray();
        if (benchmarkParameterSets.Length == 0)
        {
            throw new InvalidOperationException("Budgeted measurement requires at least one search parameter set.");
        }

        await EnsureBanditStateRowsAsync(metadataConnection, templateFingerprint, _options.BanditStrategy, cancellationToken);
        var arms = await LoadBanditArmsAsync(metadataConnection, templateFingerprint, cancellationToken);
        if (arms.Count == 0)
        {
            throw new InvalidOperationException($"Template {templateFingerprint} has no validated candidates to benchmark.");
        }

        // Admission order mirrors the recorded budget-1 allocation for comparability:
        // rule candidates before LLM candidates, then creation order.
        var admissionOrdered = arms
            .OrderBy(arm => arm.SourceDetail.StartsWith("rule:", StringComparison.OrdinalIgnoreCase) ? 0 : 1)
            .ThenBy(arm => arm.CreatedAt)
            .ThenBy(arm => arm.CandidateId.ToString(), StringComparer.Ordinal)
            .Take(_options.MeasurementBudgetPerTemplate)
            .ToArray();

        var outcomes = new List<BudgetedCandidateOutcome>();
        var measured = new List<(BanditArm Arm, Guid CandidateId, IReadOnlyList<BenchmarkPair> EvaluationPairs, PromotionEvaluation Evaluation, IReadOnlyList<BenchmarkPair> LatestPairs)>();

        for (var index = 0; index < admissionOrdered.Length; index++)
        {
            var arm = admissionOrdered[index];
            var candidateGuid = Guid.Parse(arm.CandidateId.ToString());
            Console.WriteLine(FormattableString.Invariant(
                $"Budgeted measurement slot {index + 1}/{admissionOrdered.Length}: candidate {candidateGuid} ({arm.SourceDetail})."));

            var latestPairs = await RunPairedBenchmarksAsync(
                metadataConnection,
                targetConnection,
                templateFingerprint,
                candidateGuid,
                arm.SourceDetail,
                baselineSql,
                arm.SqlText,
                benchmarkParameterSets,
                benchmarkPhase: "search",
                workloadItem,
                parameterFile: workloadItem.ParameterFile,
                cancellationToken);
            await UpdateBanditStateAsync(metadataConnection, arm, latestPairs, options, cancellationToken);

            var evaluationPairs = await LoadSearchBenchmarkPairsAsync(
                metadataConnection,
                templateFingerprint,
                candidateGuid,
                cancellationToken);
            var evaluation = PromotionEvaluator.Evaluate(evaluationPairs, _options);
            outcomes.Add(new BudgetedCandidateOutcome(candidateGuid, arm.SourceDetail, index, evaluation));
            measured.Add((arm, candidateGuid, evaluationPairs, evaluation, latestPairs));
        }

        var argmax = BudgetedSelection.SelectArgmax(outcomes);
        var ruleFirst = BudgetedSelection.RuleFirstWouldSelect(outcomes);
        var budgetedSummary = new BudgetedMeasurementSummary(
            outcomes,
            argmax?.CandidateId,
            ruleFirst?.CandidateId,
            argmax is not null && ruleFirst is not null && argmax.CandidateId == ruleFirst.CandidateId);

        var selected = argmax is not null
            ? measured.Single(entry => entry.CandidateId == argmax.CandidateId)
            : measured.OrderByDescending(entry => entry.Evaluation.ImprovementPct).First();

        Console.WriteLine(FormattableString.Invariant(
            $"Budgeted selection: argmax={(argmax is null ? "none-feasible" : argmax.CandidateId.ToString())}, rule_first={(ruleFirst is null ? "none" : ruleFirst.CandidateId.ToString())}, measured={outcomes.Count}."));

        return new BackgroundOptimizerResult(
            selected.CandidateId,
            selected.Arm.SqlText,
            selected.Arm.SourceDetail,
            selected.LatestPairs,
            selected.EvaluationPairs,
            selected.Evaluation,
            new BackgroundOptimizerSummary(
                "budgeted_argmax",
                admissionOrdered.Length,
                admissionOrdered.Length,
                selected.CandidateId,
                argmax is not null ? "argmax_measured_improvement" : "no_feasible_candidate",
                selected.Evaluation.ImprovementPct,
                arms.Count,
                selected.EvaluationPairs.Count),
            budgetedSummary);
    }

    private static BanditOptions CreateBanditOptions(RunnerOptions options)
    {
        var strategy = options.BanditStrategy == "ucb1"
            ? BanditStrategy.Ucb1
            : BanditStrategy.Thompson;

        return new BanditOptions(
            strategy,
            options.BanditObservationVariance,
            options.UcbExplorationCoefficient);
    }
}
