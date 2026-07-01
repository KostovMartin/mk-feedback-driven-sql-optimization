// SPDX-License-Identifier: GPL-3.0-or-later
using System.Data.Common;
using Npgsql;

namespace QueryOptimizer.WorkloadRunner;

internal sealed partial class ControlledWorkloadRunner
{
    private async Task RunNonControlledModeAsync(CancellationToken cancellationToken)
    {
        switch (_options.RunnerMode)
        {
            case "monitor-start":
            case "monitor-batch":
            case "monitor-complete":
            case "monitor-revalidate":
                await RunMonitoringModeAsync(cancellationToken);
                return;
            case "measure-recorded":
                await RunMeasureRecordedAsync(cancellationToken);
                return;
            case "gate-recorded":
                await RunGateRecordedAsync(cancellationToken);
                return;
            default:
                throw new InvalidOperationException($"Unsupported runner mode '{_options.RunnerMode}'.");
        }
    }

    private async Task RunMonitoringModeAsync(CancellationToken cancellationToken)
    {
        var workloadItems = await LoadWorkloadItemsAsync(cancellationToken);
        await using var metadataConnection = await OpenWithRetryAsync(_options.MetadataDbConnection, cancellationToken);
        await using var targetConnection = await TargetConnections.OpenTargetAsync(_options.TargetEngine, _options.TargetDbConnection, cancellationToken);

        foreach (var workloadItem in workloadItems)
        {
            if (IsBaselineOnly(workloadItem))
            {
                continue;
            }

            var baselineSql = await File.ReadAllTextAsync(
                Path.Combine(_options.QueriesPath, workloadItem.QueryFile), cancellationToken);
            var templateFingerprint = ComputeSha256(NormalizeSql(baselineSql));

            switch (_options.RunnerMode)
            {
                case "monitor-start":
                    await StartMonitoringAsync(metadataConnection, workloadItem, templateFingerprint, cancellationToken);
                    break;
                case "monitor-batch":
                    await RunMonitoringBatchAsync(metadataConnection, targetConnection, workloadItem, templateFingerprint, baselineSql, cancellationToken);
                    break;
                case "monitor-complete":
                    await CompleteMonitoringAsync(metadataConnection, workloadItem, templateFingerprint, cancellationToken);
                    break;
                case "monitor-revalidate":
                    await RevalidateDemotedAsync(metadataConnection, workloadItem, templateFingerprint, cancellationToken);
                    break;
            }
        }

        Console.WriteLine($"Monitoring mode '{_options.RunnerMode}' completed for {workloadItems.Count} workload entries.");
    }

    private async Task StartMonitoringAsync(
        NpgsqlConnection metadataConnection,
        WorkloadItem workloadItem,
        string templateFingerprint,
        CancellationToken cancellationToken)
    {
        var existing = await LoadMonitoringStateAsync(metadataConnection, templateFingerprint, cancellationToken);
        if (existing is not null)
        {
            Console.WriteLine($"Monitoring already started for {workloadItem.WorkloadLabel}; skipping (idempotent resume).");
            return;
        }

        var promoted = await LoadCandidateByStatusAsync(metadataConnection, templateFingerprint, "promoted", cancellationToken);
        if (promoted is null)
        {
            throw new InvalidOperationException(
                $"monitor-start: no promoted candidate found for {workloadItem.WorkloadLabel} ({templateFingerprint}). The activation phase must succeed first.");
        }

        var muRef = await LoadLatestPromoteImprovementAsync(metadataConnection, templateFingerprint, promoted.Value.CandidateId, cancellationToken);
        if (!muRef.HasValue)
        {
            throw new InvalidOperationException(
                $"monitor-start: no promote decision with improvement_pct found for candidate {promoted.Value.CandidateId}.");
        }

        // FIX 4: refuse to start monitoring if there are not enough search parameter sets
        var searchParameterSets = await LoadParameterSetsAsync(workloadItem.ParameterFile, "search", cancellationToken);
        if (searchParameterSets.Count < _options.MonitoringBatchPairs)
        {
            throw new InvalidOperationException(
                $"monitor-start: monitoring requires at least {_options.MonitoringBatchPairs} search parameter sets " +
                $"(MonitoringBatchPairs), but {workloadItem.WorkloadLabel} has only {searchParameterSets.Count}.");
        }

        MonitoringTransitions.MonitorStartStatus(promoted.Value.PromotionStatus);

        // FIX 2: status flip + monitoring_state insert + monitor_start decision in ONE transaction
        await using var transaction = await metadataConnection.BeginTransactionAsync(cancellationToken);
        await SetCandidatePromotionStatusAsync(metadataConnection, transaction, promoted.Value.CandidateId, "promoted", "monitored", cancellationToken);
        await InsertMonitoringStateAsync(metadataConnection, templateFingerprint, promoted.Value.CandidateId, muRef.Value, cancellationToken, transaction);
        await InsertMonitoringDecisionAsync(
            metadataConnection, transaction, templateFingerprint, "monitor_start", promoted.Value.CandidateId,
            "post_activation_monitoring_started", muRef.Value,
            new
            {
                mu_ref_pct = muRef.Value,
                k_pct = _options.MonitoringKPct,
                h_pct = _options.MonitoringHPct,
                tau_executions = _options.MonitoringTauExecutions,
                batch_pairs = _options.MonitoringBatchPairs,
                detector = "one_sided_cusum_batch_median_improvement"
            },
            cancellationToken);
        await transaction.CommitAsync(cancellationToken);

        // Events are non-critical audit trail, written after commit
        await InsertMonitoringEventAsync(metadataConnection, templateFingerprint, promoted.Value.CandidateId,
            "monitoring_started", null,
            new { mu_ref_pct = muRef.Value, k_pct = _options.MonitoringKPct, h_pct = _options.MonitoringHPct },
            cancellationToken);
        Console.WriteLine(FormattableString.Invariant(
            $"Monitoring started for {workloadItem.WorkloadLabel}: candidate {promoted.Value.CandidateId}, mu_ref={muRef.Value:F2}%."));
    }

    private async Task RunMonitoringBatchAsync(
        NpgsqlConnection metadataConnection,
        DbConnection targetConnection,
        WorkloadItem workloadItem,
        string templateFingerprint,
        string baselineSql,
        CancellationToken cancellationToken)
    {
        var state = await LoadMonitoringStateAsync(metadataConnection, templateFingerprint, cancellationToken);

        // FIX 1: handle legacy/partial 'signaled' state as resume-demotion
        if (state is not null && state.Status == "signaled")
        {
            Console.WriteLine($"monitor-batch: {workloadItem.WorkloadLabel} is in 'signaled' state (crash-resume); attempting atomic demotion.");
            var signaledCandidate = await LoadCandidateByStatusAsync(metadataConnection, templateFingerprint, "monitored", cancellationToken);
            if (signaledCandidate is not null)
            {
                // Candidate still 'monitored': complete the atomic demotion that was interrupted
                var searchParamSets = await LoadParameterSetsAsync(workloadItem.ParameterFile, "search", cancellationToken);
                await DemoteWithFallbackAsync(metadataConnection, templateFingerprint, signaledCandidate.Value.CandidateId,
                    state.BatchCount, state.CusumCurrent, 0.0, state, cancellationToken);

                // Post-restoration paired check after resumed demotion
                var resumeBatchParameterSets = searchParamSets.Take(state.BatchPairs).ToArray();
                var resumePostPairs = await RunPairedBenchmarksAsync(
                    metadataConnection, targetConnection, templateFingerprint, signaledCandidate.Value.CandidateId,
                    signaledCandidate.Value.SourceDetail, baselineSql, signaledCandidate.Value.SqlText, resumeBatchParameterSets,
                    benchmarkPhase: "post_restoration", workloadItem, workloadItem.ParameterFile, cancellationToken);
                var resumePostValid = resumePostPairs.Where(pair => pair.BaselineMs > 0 && pair.CandidateMs > 0).ToArray();
                var resumePostBaselineMedian = resumePostValid.Length > 0 ? Median(resumePostValid.Select(pair => pair.BaselineMs).ToArray()) : (double?)null;
                var resumePostCandidateMedian = resumePostValid.Length > 0 ? Median(resumePostValid.Select(pair => pair.CandidateMs).ToArray()) : (double?)null;
                await InsertMonitoringEventAsync(metadataConnection, templateFingerprint, signaledCandidate.Value.CandidateId,
                    "post_restoration_check", state.BatchCount,
                    new { pair_count = resumePostPairs.Count, valid_pair_count = resumePostValid.Length, baseline_median_ms = resumePostBaselineMedian, candidate_median_ms = resumePostCandidateMedian, resumed = true },
                    cancellationToken);
                Console.WriteLine($"Candidate {signaledCandidate.Value.CandidateId} demoted (resumed); fallback restored; post-restoration check recorded.");
            }
            else
            {
                // Candidate is already 'demoted': just update monitoring_state to 'demoted' and finish
                await UpdateMonitoringStateAsync(metadataConnection, state.CandidateId, state.CusumCurrent, state.BatchCount, "demoted", cancellationToken);
                Console.WriteLine($"monitor-batch: {workloadItem.WorkloadLabel} candidate already demoted; updated monitoring_state to 'demoted'.");
            }
            return;
        }

        if (state is null || state.Status != "monitoring")
        {
            Console.WriteLine($"monitor-batch: {workloadItem.WorkloadLabel} is not in active monitoring (state={state?.Status ?? "none"}); skipping.");
            return;
        }

        var candidate = await LoadCandidateByStatusAsync(metadataConnection, templateFingerprint, "monitored", cancellationToken)
            ?? throw new InvalidOperationException(
                $"monitor-batch: monitoring_state exists but no 'monitored' candidate for {workloadItem.WorkloadLabel}.");
        // FIX 5: stale-candidate guard
        if (candidate.CandidateId != state.CandidateId)
        {
            throw new InvalidOperationException(
                $"monitor-batch: loaded candidate {candidate.CandidateId} does not match monitoring_state candidate {state.CandidateId} for {workloadItem.WorkloadLabel}.");
        }
        // Pure guard: only 'monitored' may be re-measured (throws otherwise).
        MonitoringTransitions.NextStatus(candidate.PromotionStatus, cusumSignaled: false);

        var searchParameterSets = await LoadParameterSetsAsync(workloadItem.ParameterFile, "search", cancellationToken);
        var batchIndex = state.BatchCount + 1;

        // FIX 3: crash-resume idempotence — check whether this batch already ran
        var existingBatch = await LoadRemeasurementBatchRowAsync(metadataConnection, candidate.CandidateId, batchIndex, cancellationToken);
        if (existingBatch.HasValue)
        {
            // Batch already recorded (crash before state update): repair monitoring_state and resume.
            // Note: a crash BEFORE the batch row insert can leave duplicate benchmark_runs rows for the
            // re-executed batch — these are analysis-visible via run_at and do not affect correctness.
            Console.WriteLine($"monitor-batch {batchIndex} for {workloadItem.WorkloadLabel}: batch already recorded (crash-resume); repairing monitoring_state.");
            if (existingBatch.Value.Signaled)
            {
                // Proceed to FIX-1 resume-demotion path
                await DemoteWithFallbackAsync(metadataConnection, templateFingerprint, candidate.CandidateId,
                    batchIndex, existingBatch.Value.CusumAfter, 0.0, state, cancellationToken);
                var batchParamSets = searchParameterSets.Take(state.BatchPairs).ToArray();
                var resumedPostPairs = await RunPairedBenchmarksAsync(
                    metadataConnection, targetConnection, templateFingerprint, candidate.CandidateId,
                    candidate.SourceDetail, baselineSql, candidate.SqlText, batchParamSets,
                    benchmarkPhase: "post_restoration", workloadItem, workloadItem.ParameterFile, cancellationToken);
                var resumedPostValid = resumedPostPairs.Where(pair => pair.BaselineMs > 0 && pair.CandidateMs > 0).ToArray();
                var resumedPostBaselineMedian = resumedPostValid.Length > 0 ? Median(resumedPostValid.Select(pair => pair.BaselineMs).ToArray()) : (double?)null;
                var resumedPostCandidateMedian = resumedPostValid.Length > 0 ? Median(resumedPostValid.Select(pair => pair.CandidateMs).ToArray()) : (double?)null;
                await InsertMonitoringEventAsync(metadataConnection, templateFingerprint, candidate.CandidateId,
                    "post_restoration_check", batchIndex,
                    new { pair_count = resumedPostPairs.Count, valid_pair_count = resumedPostValid.Length, baseline_median_ms = resumedPostBaselineMedian, candidate_median_ms = resumedPostCandidateMedian, resumed = true },
                    cancellationToken);
                Console.WriteLine($"Candidate {candidate.CandidateId} demoted (batch-resume); post-restoration check recorded.");
            }
            else
            {
                await UpdateMonitoringStateAsync(metadataConnection, candidate.CandidateId, existingBatch.Value.CusumAfter, batchIndex, "monitoring", cancellationToken);
            }
            return;
        }

        // tau routed workload executions of the currently routed query (the candidate,
        // since the template is monitored), recorded as monitoring_routed.
        for (var i = 0; i < state.TauExecutions; i++)
        {
            var parameterSet = searchParameterSets[((batchIndex - 1) * state.TauExecutions + i) % searchParameterSets.Count];
            var measurement = await ExecuteMeasuredAsync(targetConnection, candidate.SqlText, parameterSet, cancellationToken);
            await InsertBenchmarkRunAsync(
                metadataConnection, Guid.NewGuid(), templateFingerprint, "monitoring_routed",
                candidate.CandidateId, parameterSet.ParameterSetId, executionOrder: 1, measurement,
                signedImprovementPct: null, isBaseline: false, workloadItem, workloadItem.ParameterFile,
                baselineSql, candidate.SqlText, candidate.SourceDetail, _options, cancellationToken);
        }

        // One re-measurement batch: m AB/BA pairs, identical methodology to search phase.
        var batchParameterSets = searchParameterSets.Take(state.BatchPairs).ToArray();
        var pairs = await RunPairedBenchmarksAsync(
            metadataConnection, targetConnection, templateFingerprint, candidate.CandidateId,
            candidate.SourceDetail, baselineSql, candidate.SqlText, batchParameterSets,
            benchmarkPhase: "monitoring_remeasure", workloadItem, workloadItem.ParameterFile, cancellationToken);
        var validPairs = pairs.Where(pair => pair.BaselineMs > 0 && pair.CandidateMs > 0).ToArray();

        if (validPairs.Length < state.BatchPairs)
        {
            // Degraded batch: recorded, CUSUM deliberately NOT updated (policy: skip).
            await InsertRemeasurementBatchAsync(
                metadataConnection, templateFingerprint, candidate.CandidateId, batchIndex,
                pairs.Count, validPairs.Length, null, null, null, state,
                state.CusumCurrent, state.CusumCurrent, signaled: false, degraded: true, cancellationToken);
            await InsertMonitoringEventAsync(metadataConnection, templateFingerprint, candidate.CandidateId,
                "remeasurement", batchIndex,
                new { degraded = true, pair_count = pairs.Count, valid_pair_count = validPairs.Length, policy = "degraded_batch_skips_cusum" },
                cancellationToken);
            await UpdateMonitoringStateAsync(metadataConnection, candidate.CandidateId, state.CusumCurrent, batchIndex, "monitoring", cancellationToken);
            Console.WriteLine($"monitor-batch {batchIndex} for {workloadItem.WorkloadLabel}: DEGRADED ({validPairs.Length}/{state.BatchPairs} valid pairs); CUSUM unchanged.");
            return;
        }

        var baselineMedian = Median(validPairs.Select(pair => pair.BaselineMs).ToArray());
        var candidateMedian = Median(validPairs.Select(pair => pair.CandidateMs).ToArray());
        var batchMedianImprovement = Median(validPairs.Select(pair => pair.SignedImprovementPct).ToArray());

        var update = CusumDetector.Update(
            new CusumState(state.CusumCurrent, state.BatchCount),
            state.MuRefPct, batchMedianImprovement, state.KPct, state.HPct);

        await InsertRemeasurementBatchAsync(
            metadataConnection, templateFingerprint, candidate.CandidateId, batchIndex,
            pairs.Count, validPairs.Length, baselineMedian, candidateMedian, batchMedianImprovement,
            state, state.CusumCurrent, update.State.Statistic, update.Signaled, degraded: false, cancellationToken);
        await InsertMonitoringEventAsync(metadataConnection, templateFingerprint, candidate.CandidateId,
            "remeasurement", batchIndex,
            new
            {
                batch_median_improvement_pct = batchMedianImprovement,
                baseline_median_ms = baselineMedian,
                candidate_median_ms = candidateMedian,
                cusum_before = state.CusumCurrent,
                cusum_after = update.State.Statistic,
                signaled = update.Signaled
            },
            cancellationToken);

        Console.WriteLine(FormattableString.Invariant(
            $"monitor-batch {batchIndex} for {workloadItem.WorkloadLabel}: x_i={batchMedianImprovement:F2}%, S={update.State.Statistic:F3}, signaled={update.Signaled}."));

        if (!update.Signaled)
        {
            await UpdateMonitoringStateAsync(metadataConnection, candidate.CandidateId, update.State.Statistic, batchIndex, "monitoring", cancellationToken);
            return;
        }

        // FIX 1: go straight from regression_detected to the atomic DemoteWithFallbackAsync;
        // the 'signaled' status update is no longer written separately — it is included inside
        // DemoteWithFallbackAsync's transaction as 'demoted', making demotion a single atomic step.
        await InsertMonitoringEventAsync(metadataConnection, templateFingerprint, candidate.CandidateId,
            "regression_detected", batchIndex,
            new { cusum_statistic = update.State.Statistic, h_pct = state.HPct }, cancellationToken);
        await DemoteWithFallbackAsync(metadataConnection, templateFingerprint, candidate.CandidateId,
            batchIndex, update.State.Statistic, batchMedianImprovement, state, cancellationToken);

        // Post-restoration paired check: baseline route recovered, candidate still regressed.
        var postPairs = await RunPairedBenchmarksAsync(
            metadataConnection, targetConnection, templateFingerprint, candidate.CandidateId,
            candidate.SourceDetail, baselineSql, candidate.SqlText, batchParameterSets,
            benchmarkPhase: "post_restoration", workloadItem, workloadItem.ParameterFile, cancellationToken);
        var postValid = postPairs.Where(pair => pair.BaselineMs > 0 && pair.CandidateMs > 0).ToArray();
        var postBaselineMedian = postValid.Length > 0 ? Median(postValid.Select(pair => pair.BaselineMs).ToArray()) : (double?)null;
        var postCandidateMedian = postValid.Length > 0 ? Median(postValid.Select(pair => pair.CandidateMs).ToArray()) : (double?)null;
        await InsertMonitoringEventAsync(metadataConnection, templateFingerprint, candidate.CandidateId,
            "post_restoration_check", batchIndex,
            new
            {
                pair_count = postPairs.Count,
                valid_pair_count = postValid.Length,
                baseline_median_ms = postBaselineMedian,
                candidate_median_ms = postCandidateMedian
            },
            cancellationToken);
        Console.WriteLine($"Candidate {candidate.CandidateId} demoted; fallback restored; post-restoration check recorded.");
    }

    private async Task CompleteMonitoringAsync(
        NpgsqlConnection metadataConnection,
        WorkloadItem workloadItem,
        string templateFingerprint,
        CancellationToken cancellationToken)
    {
        var state = await LoadMonitoringStateAsync(metadataConnection, templateFingerprint, cancellationToken);
        if (state is null || state.Status != "monitoring")
        {
            Console.WriteLine($"monitor-complete: {workloadItem.WorkloadLabel} not in active monitoring (state={state?.Status ?? "none"}); skipping.");
            return;
        }

        var candidate = await LoadCandidateByStatusAsync(metadataConnection, templateFingerprint, "monitored", cancellationToken)
            ?? throw new InvalidOperationException($"monitor-complete: no monitored candidate for {workloadItem.WorkloadLabel}.");
        // FIX 5: stale-candidate guard
        if (candidate.CandidateId != state.CandidateId)
        {
            throw new InvalidOperationException(
                $"monitor-complete: loaded candidate {candidate.CandidateId} does not match monitoring_state candidate {state.CandidateId} for {workloadItem.WorkloadLabel}.");
        }
        MonitoringTransitions.MonitorOkStatus(candidate.PromotionStatus);

        // FIX 4: refuse to certify if there is no positive non-degraded evidence
        if (state.BatchCount == 0)
        {
            throw new InvalidOperationException(
                $"monitor-complete: refusing to certify {workloadItem.WorkloadLabel} — batch_count is 0; no monitoring evidence was collected.");
        }
        var nonDegradedCount = await CountNonDegradedBatchesAsync(metadataConnection, candidate.CandidateId, cancellationToken);
        if (nonDegradedCount == 0)
        {
            throw new InvalidOperationException(
                $"monitor-complete: refusing to certify {workloadItem.WorkloadLabel} — all {state.BatchCount} batch(es) were degraded; " +
                $"cannot certify monitoring_ok from degraded/zero evidence.");
        }

        // FIX 2: status flip + monitor_ok decision + state update to 'completed_ok' in ONE transaction
        await using var transaction = await metadataConnection.BeginTransactionAsync(cancellationToken);
        await SetCandidatePromotionStatusAsync(metadataConnection, transaction, candidate.CandidateId, "monitored", "promoted", cancellationToken);
        await InsertMonitoringDecisionAsync(
            metadataConnection, transaction, templateFingerprint, "monitor_ok", candidate.CandidateId,
            "monitoring_horizon_completed_no_signal", null,
            new { batches = state.BatchCount, cusum_final = state.CusumCurrent, h_pct = state.HPct }, cancellationToken);
        await UpdateMonitoringStateAsync(metadataConnection, candidate.CandidateId, state.CusumCurrent, state.BatchCount, "completed_ok", cancellationToken, transaction);
        await transaction.CommitAsync(cancellationToken);

        // Event is non-critical audit trail, written after commit
        await InsertMonitoringEventAsync(metadataConnection, templateFingerprint, candidate.CandidateId,
            "monitor_ok", state.BatchCount,
            new { cusum_final = state.CusumCurrent }, cancellationToken);
        Console.WriteLine($"monitor-complete: {workloadItem.WorkloadLabel} finished the horizon with no signal (negative control evidence).");
    }

    private async Task RevalidateDemotedAsync(
        NpgsqlConnection metadataConnection,
        WorkloadItem workloadItem,
        string templateFingerprint,
        CancellationToken cancellationToken)
    {
        var demoted = await LoadCandidateByStatusAsync(metadataConnection, templateFingerprint, "demoted", cancellationToken);
        if (demoted is null)
        {
            Console.WriteLine($"monitor-revalidate: no demoted candidate for {workloadItem.WorkloadLabel}; skipping.");
            return;
        }

        MonitoringTransitions.RevalidateStatus(demoted.Value.PromotionStatus);
        await SetCandidatePromotionStatusAsync(metadataConnection, null, demoted.Value.CandidateId, "demoted", "pool", cancellationToken);
        await InsertMonitoringDecisionAsync(
            metadataConnection, null, templateFingerprint, "revalidate", demoted.Value.CandidateId,
            "demoted_candidate_returned_to_pool_no_automatic_reactivation", null,
            new { note = "revalidation returns the candidate to the pool only; activation requires fresh paired evidence" },
            cancellationToken);
        await InsertMonitoringEventAsync(metadataConnection, templateFingerprint, demoted.Value.CandidateId,
            "revalidated", null, new { to_status = "pool" }, cancellationToken);
        Console.WriteLine($"monitor-revalidate: candidate {demoted.Value.CandidateId} returned to the candidate pool.");
    }
}
