// SPDX-License-Identifier: GPL-3.0-or-later
using System.Text.Json;
using Npgsql;
using NpgsqlTypes;

namespace QueryOptimizer.WorkloadRunner;

internal sealed partial class ControlledWorkloadRunner
{
    // Replay measurement of candidates recorded by a prior run. Measurement only:
    // this mode contains no promotion path; semantic validation is NOT re-run here,
    // the provenance run's validation record is referenced instead.
    private async Task RunMeasureRecordedAsync(CancellationToken cancellationToken)
    {
        if (string.IsNullOrWhiteSpace(_options.RecordedCandidatesFile))
        {
            throw new InvalidOperationException("RECORDED_CANDIDATES_FILE must be set for measure-recorded mode.");
        }

        await using var entriesStream = File.OpenRead(_options.RecordedCandidatesFile);
        var entries = await JsonSerializer.DeserializeAsync<List<RecordedCandidateEntry>>(entriesStream, JsonOptions, cancellationToken)
            ?? throw new InvalidOperationException($"No entries found in {_options.RecordedCandidatesFile}.");

        await using var metadataConnection = await OpenWithRetryAsync(_options.MetadataDbConnection, cancellationToken);
        await using var targetConnection = await TargetConnections.OpenTargetAsync(_options.TargetEngine, _options.TargetDbConnection, cancellationToken);

        // FIX 6: pre-scan all entries and throw on duplicate (QueryFile, canonical candidate hash) pairs
        var seenKeys = new Dictionary<(string QueryFile, string CanonicalHash), int>();
        for (var scanIndex = 0; scanIndex < entries.Count; scanIndex++)
        {
            var e = entries[scanIndex];
            var key = (e.QueryFile, ComputeSha256(NormalizeSql(e.CandidateSql)));
            if (seenKeys.TryGetValue(key, out var firstIndex))
            {
                throw new InvalidOperationException(
                    $"measure-recorded: duplicate recorded candidate (same query file and canonical hash) at entries[{firstIndex}] and entries[{scanIndex}]: " +
                    $"query_file='{e.QueryFile}', workload_label='{e.WorkloadLabel}'.");
            }
            seenKeys[key] = scanIndex;
        }

        var completed = 0;
        var failed = 0;
        foreach (var entry in entries)
        {
            var startedAt = DateTimeOffset.UtcNow;
            var workloadItem = new WorkloadItem(
                entry.QueryFile,
                entry.ParameterFile,
                null,
                "measure-recorded",
                entry.WorkloadLabel,
                $"Replay measurement of recorded candidate {entry.ProvenanceCandidateId} from run {entry.ProvenanceRunId}.");

            // FIX 8: resume safety — skip if this entry was already successfully measured
            var alreadyMeasured = await WorkloadCaseResultExistsAsync(
                metadataConnection, entry.WorkloadLabel, "measured_recorded_candidate", cancellationToken);
            if (alreadyMeasured)
            {
                Console.WriteLine($"measure-recorded: {entry.WorkloadLabel} already measured (crash-resume); skipping.");
                completed++;
                continue;
            }

            var stage = "load_query";
            try
            {
                var baselineSql = await File.ReadAllTextAsync(Path.Combine(_options.QueriesPath, entry.QueryFile), cancellationToken);
                var parameterSets = await LoadParameterSetsAsync(entry.ParameterFile, "search", cancellationToken);
                var templateFingerprint = ComputeSha256(NormalizeSql(baselineSql));
                await UpsertTemplateAsync(metadataConnection, templateFingerprint, NormalizeSql(baselineSql), [], cancellationToken);

                stage = "invocation";
                var invocationId = Guid.NewGuid();
                // FIX 7: sentinel value documents that no schema context is loaded in this mode
                await InsertInvocationAsync(metadataConnection, invocationId, templateFingerprint, "no-schema-context-replay", workloadItem, cancellationToken);
                await CompleteInvocationAsync(metadataConnection, invocationId, new GenerateCandidatesResponse(), cancellationToken);

                stage = "candidate_insert";
                var candidateId = await InsertRecordedCandidateAsync(metadataConnection, templateFingerprint, invocationId, entry, cancellationToken);

                stage = "benchmark";
                var benchmarkParameterSets = parameterSets
                    .Take(Math.Max(1, _options.BackgroundOptimizerParameterLimit))
                    .ToArray();
                var pairs = await RunPairedBenchmarksAsync(
                    metadataConnection, targetConnection, templateFingerprint, candidateId,
                    entry.SourceDetail, baselineSql, entry.CandidateSql, benchmarkParameterSets,
                    benchmarkPhase: "search", workloadItem, entry.ParameterFile, cancellationToken);
                var evaluation = PromotionEvaluator.Evaluate(pairs, _options);

                PrintBenchmarkSummary(pairs, entry.WorkloadLabel, "search", _options.PromotionMinimumImprovementPct);
                Console.WriteLine(FormattableString.Invariant(
                    $"measure-recorded: {entry.WorkloadLabel} improvement={evaluation.ImprovementPct:F2}%, p_value={FormatNullable(evaluation.PValue)}, would_satisfy_constraints={evaluation.Promoted} (no activation in this mode)."));

                var result = CreateCaseResult(
                    status: "completed",
                    outcome: "measured_recorded_candidate",
                    failureStage: null,
                    failureReason: null,
                    failureDetail: null,
                    templateFingerprint,
                    invocationId,
                    candidateId,
                    searchParameterSetCount: parameterSets.Count,
                    heldOutParameterSetCount: 0,
                    generation: null,
                    equivalencePassed: null,
                    benchmarkPairs: pairs,
                    heldOutPairs: [],
                    baselineMedianMs: evaluation.BaselineMedianMs,
                    candidateMedianMs: evaluation.CandidateMedianMs,
                    improvementPct: evaluation.ImprovementPct,
                    startedAt,
                    details: new
                    {
                        mode = "measure-recorded",
                        provenance_run_id = entry.ProvenanceRunId,
                        provenance_candidate_id = entry.ProvenanceCandidateId,
                        validated_in_provenance_run = true,
                        revalidated_in_this_run = false,
                        evaluation,
                        note = "Measurement-only replay; constraints reported, no activation."
                    });
                await InsertWorkloadCaseResultAsync(metadataConnection, workloadItem, result, cancellationToken);
                completed++;
            }
            catch (Exception ex) when (ex is not OperationCanceledException)
            {
                // FIX 8: mirror RunTemplateAsync's per-entry exception handling pattern
                failed++;
                Console.Error.WriteLine(
                    $"measure-recorded: {entry.WorkloadLabel} failed at stage '{stage}': {ex.Message}");
                var failedResult = CreateCaseResult(
                    status: "failed",
                    outcome: "exception",
                    failureStage: stage,
                    failureReason: ex.Message,
                    failureDetail: ex.ToString(),
                    templateFingerprint: null,
                    invocationId: null,
                    candidateId: null,
                    searchParameterSetCount: 0,
                    heldOutParameterSetCount: 0,
                    generation: null,
                    equivalencePassed: null,
                    benchmarkPairs: [],
                    heldOutPairs: [],
                    baselineMedianMs: null,
                    candidateMedianMs: null,
                    improvementPct: null,
                    startedAt,
                    details: new { exception_type = ex.GetType().FullName, failed_stage = stage });
                try
                {
                    await InsertWorkloadCaseResultAsync(metadataConnection, workloadItem, failedResult, cancellationToken);
                }
                catch (Exception recordEx)
                {
                    Console.Error.WriteLine($"measure-recorded: could not record failure row for {entry.WorkloadLabel}: {recordEx.Message}");
                }
            }
        }

        Console.WriteLine($"measure-recorded completed: {completed} measured, {failed} failed, {entries.Count} total.");
    }

    private static async Task<Guid> InsertRecordedCandidateAsync(
        NpgsqlConnection connection,
        string templateFingerprint,
        Guid invocationId,
        RecordedCandidateEntry entry,
        CancellationToken cancellationToken)
    {
        var generationMetadata = JsonSerializer.Serialize(
            new
            {
                replay = true,
                provenance_run_id = entry.ProvenanceRunId,
                provenance_candidate_id = entry.ProvenanceCandidateId,
                validated_in_provenance_run = true
            },
            JsonOptions);

        await using var command = connection.CreateCommand();
        command.CommandText = """
            INSERT INTO candidates (
                id, template_fingerprint, sql_text, canonical_hash, source_type,
                source_detail, generation_metadata, applied_rules, invocation_id,
                safety_status, semantic_status)
            VALUES (
                @id, @templateFingerprint, @sqlText, @canonicalHash, @sourceType,
                @sourceDetail, @generationMetadata, @appliedRules, @invocationId,
                'safe', 'unvalidated')
            ON CONFLICT (template_fingerprint, canonical_hash) DO UPDATE SET
                invocation_id = EXCLUDED.invocation_id,
                generation_metadata = EXCLUDED.generation_metadata,
                updated_at = now()
            RETURNING id;
            """;
        command.Parameters.AddWithValue("id", Guid.NewGuid());
        command.Parameters.AddWithValue("templateFingerprint", templateFingerprint);
        command.Parameters.AddWithValue("sqlText", entry.CandidateSql);
        command.Parameters.AddWithValue("canonicalHash", ComputeSha256(NormalizeSql(entry.CandidateSql)));
        command.Parameters.AddWithValue("sourceType", entry.SourceType);
        command.Parameters.AddWithValue("sourceDetail", entry.SourceDetail);
        command.Parameters.Add(new NpgsqlParameter("generationMetadata", NpgsqlDbType.Jsonb) { Value = generationMetadata });
        command.Parameters.AddWithValue("appliedRules", Array.Empty<string>());
        command.Parameters.AddWithValue("invocationId", invocationId);
        var result = await command.ExecuteScalarAsync(cancellationToken);
        return result is Guid id ? id : throw new InvalidOperationException("Recorded candidate insert did not return an id.");
    }
}
