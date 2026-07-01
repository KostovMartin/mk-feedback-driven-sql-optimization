// SPDX-License-Identifier: GPL-3.0-or-later
using System.Text.Json;
using Npgsql;

namespace QueryOptimizer.WorkloadRunner;

internal sealed partial class ControlledWorkloadRunner
{
    // Replay recorded validated candidates through the PostgreSQL adversarial equivalence gate.
    // This mode is gate-only: there is no benchmarking and no promotion path. Each recorded
    // candidate is parsed, its schema context is loaded, and the existing validate-equivalence
    // endpoint is invoked with the adversarial gate enabled. The adversarial verdict (if any)
    // is persisted to formal_equivalence_checks. The provenance run already validated these
    // candidates by full row comparison; this run only collects formal-gate evidence.
    private async Task RunGateRecordedAsync(CancellationToken cancellationToken)
    {
        if (string.IsNullOrWhiteSpace(_options.RecordedCandidatesFile))
        {
            throw new InvalidOperationException("RECORDED_CANDIDATES_FILE must be set for gate-recorded mode.");
        }

        await using var entriesStream = File.OpenRead(_options.RecordedCandidatesFile);
        var entries = await JsonSerializer.DeserializeAsync<List<RecordedCandidateEntry>>(entriesStream, JsonOptions, cancellationToken)
            ?? throw new InvalidOperationException($"No entries found in {_options.RecordedCandidatesFile}.");

        await using var metadataConnection = await OpenWithRetryAsync(_options.MetadataDbConnection, cancellationToken);
        await using var targetConnection = await TargetConnections.OpenTargetAsync(_options.TargetEngine, _options.TargetDbConnection, cancellationToken);

        var attempted = 0;
        var supported = 0;
        var failed = 0;
        var gateRecorded = 0;

        foreach (var entry in entries)
        {
            var stage = "load_query";
            try
            {
                var baselineSql = await File.ReadAllTextAsync(
                    Path.Combine(_options.QueriesPath, entry.QueryFile), cancellationToken);
                var normalizedSql = NormalizeSql(baselineSql);
                var templateFingerprint = ComputeSha256(normalizedSql);

                stage = "parse";
                var parse = await PostJsonAsync<ParseAnalyzeResponse>(
                    "parse-and-analyze",
                    new { sql = normalizedSql, check_fragment = true },
                    cancellationToken);

                stage = "schema_context";
                var schemaContext = await LoadSchemaContextAsync(targetConnection, _options.TargetEngine, parse.TablesReferenced, cancellationToken);

                stage = "upsert_template";
                await UpsertTemplateAsync(metadataConnection, templateFingerprint, normalizedSql, parse.TablesReferenced, cancellationToken);

                stage = "invocation";
                var invocationId = Guid.NewGuid();
                var workloadItem = new WorkloadItem(
                    entry.QueryFile,
                    entry.ParameterFile,
                    null,
                    "gate-recorded",
                    entry.WorkloadLabel,
                    $"Adversarial-gate replay of recorded candidate {entry.ProvenanceCandidateId} from run {entry.ProvenanceRunId}.");
                await InsertInvocationAsync(metadataConnection, invocationId, templateFingerprint, schemaContext.SnapshotHash, workloadItem, cancellationToken);
                await CompleteInvocationAsync(metadataConnection, invocationId, new GenerateCandidatesResponse(), cancellationToken);

                stage = "candidate_insert";
                var candidateId = await InsertRecordedCandidateAsync(metadataConnection, templateFingerprint, invocationId, entry, cancellationToken);

                stage = "parameter_signature";
                var parameterSets = await LoadParameterSetsAsync(entry.ParameterFile, "search", cancellationToken);
                var firstParameterSet = parameterSets.Count > 0 ? parameterSets[0] : null;
                var parameterSignature = firstParameterSet is null
                    ? Array.Empty<object>()
                    : firstParameterSet.Parameters
                        .Select(p => (object)new { position = p.Position, type = p.Type })
                        .ToArray();
                var validationParameterSets = firstParameterSet is null
                    ? Array.Empty<ParameterSet>()
                    : new[] { firstParameterSet };

                stage = "validate_equivalence";
                var response = await ValidateEquivalenceAsync(
                    candidateId,
                    normalizedSql,
                    entry.CandidateSql,
                    validationParameterSets,
                    schemaContext,
                    parameterSignature,
                    cancellationToken);

                attempted++;
                var adversarial = response.AdversarialResult;
                if (adversarial is not null)
                {
                    stage = "persist_gate";
                    await InsertFormalEquivalenceCheckAsync(metadataConnection, candidateId, templateFingerprint, adversarial, cancellationToken);
                    gateRecorded++;
                    if (adversarial.SupportedFragment)
                    {
                        supported++;
                    }

                    Console.WriteLine(FormattableString.Invariant(
                        $"gate-recorded: {entry.WorkloadLabel} status={adversarial.Status}, supported_fragment={adversarial.SupportedFragment}, instances_tried={adversarial.InstancesTried}, valid_instances={adversarial.ValidInstances}."));
                }
                else
                {
                    Console.WriteLine(
                        $"gate-recorded: {entry.WorkloadLabel} returned no adversarial_result (gate not attempted); nothing persisted.");
                }
            }
            catch (Exception ex) when (ex is not OperationCanceledException)
            {
                failed++;
                Console.Error.WriteLine(
                    $"gate-recorded: {entry.WorkloadLabel} failed at stage '{stage}': {ex.Message}");
            }
        }

        Console.WriteLine(
            $"gate-recorded completed: {attempted} gated, {supported} supported-fragment, {gateRecorded} gate rows written, {failed} failed, {entries.Count} total.");
    }
}
