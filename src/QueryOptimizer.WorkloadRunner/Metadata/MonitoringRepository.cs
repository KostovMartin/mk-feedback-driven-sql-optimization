// SPDX-License-Identifier: GPL-3.0-or-later
using System.Text.Json;
using Npgsql;
using NpgsqlTypes;

namespace QueryOptimizer.WorkloadRunner;

internal sealed record MonitoringStateRow(
    Guid CandidateId,
    string TemplateFingerprint,
    double MuRefPct,
    double KPct,
    double HPct,
    int TauExecutions,
    int BatchPairs,
    double CusumCurrent,
    int BatchCount,
    string Status);

internal sealed partial class ControlledWorkloadRunner
{
    private async Task<MonitoringStateRow?> LoadMonitoringStateAsync(
        NpgsqlConnection connection,
        string templateFingerprint,
        CancellationToken cancellationToken)
    {
        await using var command = connection.CreateCommand();
        command.CommandText = """
            SELECT candidate_id, template_fingerprint, mu_ref_pct, k_pct, h_pct,
                   tau_executions, batch_pairs, cusum_current, batch_count, status
            FROM monitoring_state
            WHERE experiment_run_id = @experimentRunId
              AND template_fingerprint = @templateFingerprint;
            """;
        command.Parameters.AddWithValue("experimentRunId", _options.ExperimentRunId);
        command.Parameters.AddWithValue("templateFingerprint", templateFingerprint);

        await using var reader = await command.ExecuteReaderAsync(cancellationToken);
        if (!await reader.ReadAsync(cancellationToken))
        {
            return null;
        }

        return new MonitoringStateRow(
            reader.GetGuid(0),
            reader.GetString(1),
            reader.GetDouble(2),
            reader.GetDouble(3),
            reader.GetDouble(4),
            reader.GetInt32(5),
            reader.GetInt32(6),
            reader.GetDouble(7),
            reader.GetInt32(8),
            reader.GetString(9));
    }

    private async Task InsertMonitoringStateAsync(
        NpgsqlConnection connection,
        string templateFingerprint,
        Guid candidateId,
        double muRefPct,
        CancellationToken cancellationToken,
        NpgsqlTransaction? transaction = null)  // FIX 2: optional transaction for atomic start
    {
        await using var command = connection.CreateCommand();
        command.Transaction = transaction;
        command.CommandText = """
            INSERT INTO monitoring_state (
                experiment_run_id, template_fingerprint, candidate_id,
                mu_ref_pct, k_pct, h_pct, tau_executions, batch_pairs)
            VALUES (@experimentRunId, @templateFingerprint, @candidateId,
                    @muRefPct, @kPct, @hPct, @tauExecutions, @batchPairs);
            """;
        command.Parameters.AddWithValue("experimentRunId", _options.ExperimentRunId);
        command.Parameters.AddWithValue("templateFingerprint", templateFingerprint);
        command.Parameters.AddWithValue("candidateId", candidateId);
        command.Parameters.AddWithValue("muRefPct", muRefPct);
        command.Parameters.AddWithValue("kPct", _options.MonitoringKPct);
        command.Parameters.AddWithValue("hPct", _options.MonitoringHPct);
        command.Parameters.AddWithValue("tauExecutions", _options.MonitoringTauExecutions);
        command.Parameters.AddWithValue("batchPairs", _options.MonitoringBatchPairs);
        await command.ExecuteNonQueryAsync(cancellationToken);
    }

    private async Task UpdateMonitoringStateAsync(
        NpgsqlConnection connection,
        Guid candidateId,
        double cusumCurrent,
        int batchCount,
        string status,
        CancellationToken cancellationToken,
        NpgsqlTransaction? transaction = null)  // FIX 1: optional transaction for atomic demotion
    {
        await using var command = connection.CreateCommand();
        command.Transaction = transaction;
        command.CommandText = """
            UPDATE monitoring_state
            SET cusum_current = @cusumCurrent,
                batch_count = @batchCount,
                status = @status,
                updated_at = now()
            WHERE experiment_run_id = @experimentRunId
              AND candidate_id = @candidateId;
            """;
        command.Parameters.AddWithValue("cusumCurrent", cusumCurrent);
        command.Parameters.AddWithValue("batchCount", batchCount);
        command.Parameters.AddWithValue("status", status);
        command.Parameters.AddWithValue("experimentRunId", _options.ExperimentRunId);
        command.Parameters.AddWithValue("candidateId", candidateId);
        var rows = await command.ExecuteNonQueryAsync(cancellationToken);
        // FIX 5: guard against stale/missing monitoring_state row
        if (rows != 1)
        {
            throw new InvalidOperationException(
                $"UpdateMonitoringStateAsync affected {rows} rows for candidate {candidateId}; expected exactly 1.");
        }
    }

    private async Task InsertRemeasurementBatchAsync(
        NpgsqlConnection connection,
        string templateFingerprint,
        Guid candidateId,
        int batchIndex,
        int pairCount,
        int validPairCount,
        double? baselineMedianMs,
        double? candidateMedianMs,
        double? batchMedianImprovementPct,
        MonitoringStateRow state,
        double cusumBefore,
        double cusumAfter,
        bool signaled,
        bool degraded,
        CancellationToken cancellationToken)
    {
        await using var command = connection.CreateCommand();
        command.CommandText = """
            INSERT INTO remeasurement_batches (
                experiment_run_id, template_fingerprint, candidate_id, batch_index,
                pair_count, valid_pair_count, baseline_median_ms, candidate_median_ms,
                batch_median_improvement_pct, mu_ref_pct, k_pct, h_pct,
                cusum_before, cusum_after, signaled, degraded)
            VALUES (@experimentRunId, @templateFingerprint, @candidateId, @batchIndex,
                    @pairCount, @validPairCount, @baselineMedianMs, @candidateMedianMs,
                    @batchMedianImprovementPct, @muRefPct, @kPct, @hPct,
                    @cusumBefore, @cusumAfter, @signaled, @degraded);
            """;
        command.Parameters.AddWithValue("experimentRunId", _options.ExperimentRunId);
        command.Parameters.AddWithValue("templateFingerprint", templateFingerprint);
        command.Parameters.AddWithValue("candidateId", candidateId);
        command.Parameters.AddWithValue("batchIndex", batchIndex);
        command.Parameters.AddWithValue("pairCount", pairCount);
        command.Parameters.AddWithValue("validPairCount", validPairCount);
        command.Parameters.Add(new NpgsqlParameter("baselineMedianMs", NpgsqlDbType.Double)
        {
            Value = baselineMedianMs.HasValue ? baselineMedianMs.Value : DBNull.Value
        });
        command.Parameters.Add(new NpgsqlParameter("candidateMedianMs", NpgsqlDbType.Double)
        {
            Value = candidateMedianMs.HasValue ? candidateMedianMs.Value : DBNull.Value
        });
        command.Parameters.Add(new NpgsqlParameter("batchMedianImprovementPct", NpgsqlDbType.Double)
        {
            Value = batchMedianImprovementPct.HasValue ? batchMedianImprovementPct.Value : DBNull.Value
        });
        command.Parameters.AddWithValue("muRefPct", state.MuRefPct);
        command.Parameters.AddWithValue("kPct", state.KPct);
        command.Parameters.AddWithValue("hPct", state.HPct);
        command.Parameters.AddWithValue("cusumBefore", cusumBefore);
        command.Parameters.AddWithValue("cusumAfter", cusumAfter);
        command.Parameters.AddWithValue("signaled", signaled);
        command.Parameters.AddWithValue("degraded", degraded);
        await command.ExecuteNonQueryAsync(cancellationToken);
    }

    private async Task InsertMonitoringEventAsync(
        NpgsqlConnection connection,
        string templateFingerprint,
        Guid? candidateId,
        string eventType,
        int? batchIndex,
        object details,
        CancellationToken cancellationToken)
    {
        await using var command = connection.CreateCommand();
        command.CommandText = """
            INSERT INTO monitoring_events (
                experiment_run_id, template_fingerprint, candidate_id,
                event_type, batch_index, details)
            VALUES (@experimentRunId, @templateFingerprint, @candidateId,
                    @eventType, @batchIndex, @details);
            """;
        command.Parameters.AddWithValue("experimentRunId", _options.ExperimentRunId);
        command.Parameters.AddWithValue("templateFingerprint", templateFingerprint);
        command.Parameters.Add(new NpgsqlParameter("candidateId", NpgsqlDbType.Uuid)
        {
            Value = candidateId.HasValue ? candidateId.Value : DBNull.Value
        });
        command.Parameters.AddWithValue("eventType", eventType);
        command.Parameters.Add(new NpgsqlParameter("batchIndex", NpgsqlDbType.Integer)
        {
            Value = batchIndex.HasValue ? batchIndex.Value : DBNull.Value
        });
        command.Parameters.Add(new NpgsqlParameter("details", NpgsqlDbType.Jsonb)
        {
            Value = JsonSerializer.Serialize(details, JsonOptions)
        });
        await command.ExecuteNonQueryAsync(cancellationToken);
    }

    private static async Task<(Guid CandidateId, string SqlText, string SourceDetail, string PromotionStatus)?> LoadCandidateByStatusAsync(
        NpgsqlConnection connection,
        string templateFingerprint,
        string promotionStatus,
        CancellationToken cancellationToken)
    {
        await using var command = connection.CreateCommand();
        command.CommandText = """
            SELECT id, sql_text, source_detail, promotion_status
            FROM candidates
            WHERE template_fingerprint = @templateFingerprint
              AND promotion_status = @promotionStatus
            ORDER BY updated_at DESC
            LIMIT 1;
            """;
        command.Parameters.AddWithValue("templateFingerprint", templateFingerprint);
        command.Parameters.AddWithValue("promotionStatus", promotionStatus);

        await using var reader = await command.ExecuteReaderAsync(cancellationToken);
        if (!await reader.ReadAsync(cancellationToken))
        {
            return null;
        }

        return (reader.GetGuid(0), reader.GetString(1), reader.GetString(2), reader.GetString(3));
    }

    private static async Task<double?> LoadLatestPromoteImprovementAsync(
        NpgsqlConnection connection,
        string templateFingerprint,
        Guid candidateId,
        CancellationToken cancellationToken)
    {
        await using var command = connection.CreateCommand();
        command.CommandText = """
            SELECT improvement_pct
            FROM decisions
            WHERE template_fingerprint = @templateFingerprint
              AND candidate_id = @candidateId
              AND decision_type = 'promote'
            ORDER BY decided_at DESC
            LIMIT 1;
            """;
        command.Parameters.AddWithValue("templateFingerprint", templateFingerprint);
        command.Parameters.AddWithValue("candidateId", candidateId);
        var result = await command.ExecuteScalarAsync(cancellationToken);
        return result is double value ? value : null;
    }

    private static async Task SetCandidatePromotionStatusAsync(
        NpgsqlConnection connection,
        NpgsqlTransaction? transaction,
        Guid candidateId,
        string fromStatus,
        string toStatus,
        CancellationToken cancellationToken)
    {
        await using var command = connection.CreateCommand();
        command.Transaction = transaction;
        command.CommandText = """
            UPDATE candidates
            SET promotion_status = @toStatus,
                updated_at = now()
            WHERE id = @candidateId
              AND promotion_status = @fromStatus;
            """;
        command.Parameters.AddWithValue("toStatus", toStatus);
        command.Parameters.AddWithValue("candidateId", candidateId);
        command.Parameters.AddWithValue("fromStatus", fromStatus);
        var rows = await command.ExecuteNonQueryAsync(cancellationToken);
        if (rows != 1)
        {
            throw new InvalidOperationException(
                $"Candidate {candidateId} was not in promotion status '{fromStatus}'; transition to '{toStatus}' refused.");
        }
    }

    private async Task InsertMonitoringDecisionAsync(
        NpgsqlConnection connection,
        NpgsqlTransaction? transaction,
        string templateFingerprint,
        string decisionType,
        Guid candidateId,
        string reason,
        double? improvementPct,
        object benchmarkSummary,
        CancellationToken cancellationToken)
    {
        await using var command = connection.CreateCommand();
        command.Transaction = transaction;
        command.CommandText = """
            INSERT INTO decisions (
                template_fingerprint, decision_type, candidate_id, reason,
                improvement_pct, benchmark_summary)
            VALUES (@templateFingerprint, @decisionType, @candidateId, @reason,
                    @improvementPct, @benchmarkSummary);
            """;
        command.Parameters.AddWithValue("templateFingerprint", templateFingerprint);
        command.Parameters.AddWithValue("decisionType", decisionType);
        command.Parameters.AddWithValue("candidateId", candidateId);
        command.Parameters.AddWithValue("reason", reason);
        command.Parameters.Add(new NpgsqlParameter("improvementPct", NpgsqlDbType.Double)
        {
            Value = improvementPct.HasValue ? improvementPct.Value : DBNull.Value
        });
        command.Parameters.Add(new NpgsqlParameter("benchmarkSummary", NpgsqlDbType.Jsonb)
        {
            Value = JsonSerializer.Serialize(benchmarkSummary, JsonOptions)
        });
        await command.ExecuteNonQueryAsync(cancellationToken);
    }

    // FIX 3: query a single remeasurement_batches row for idempotence check on crash-resume
    private async Task<(double CusumAfter, bool Signaled)?> LoadRemeasurementBatchRowAsync(
        NpgsqlConnection connection,
        Guid candidateId,
        int batchIndex,
        CancellationToken cancellationToken)
    {
        await using var command = connection.CreateCommand();
        command.CommandText = """
            SELECT cusum_after, signaled
            FROM remeasurement_batches
            WHERE experiment_run_id = @experimentRunId
              AND candidate_id = @candidateId
              AND batch_index = @batchIndex
            LIMIT 1;
            """;
        command.Parameters.AddWithValue("experimentRunId", _options.ExperimentRunId);
        command.Parameters.AddWithValue("candidateId", candidateId);
        command.Parameters.AddWithValue("batchIndex", batchIndex);
        await using var reader = await command.ExecuteReaderAsync(cancellationToken);
        if (!await reader.ReadAsync(cancellationToken))
        {
            return null;
        }

        var cusumAfter = reader.IsDBNull(0) ? 0.0 : reader.GetDouble(0);
        var signaled = reader.GetBoolean(1);
        return (cusumAfter, signaled);
    }

    // FIX 4: count non-degraded (valid) remeasurement batches for certification guard
    private async Task<int> CountNonDegradedBatchesAsync(
        NpgsqlConnection connection,
        Guid candidateId,
        CancellationToken cancellationToken)
    {
        await using var command = connection.CreateCommand();
        command.CommandText = """
            SELECT COUNT(*)
            FROM remeasurement_batches
            WHERE experiment_run_id = @experimentRunId
              AND candidate_id = @candidateId
              AND degraded = false;
            """;
        command.Parameters.AddWithValue("experimentRunId", _options.ExperimentRunId);
        command.Parameters.AddWithValue("candidateId", candidateId);
        var result = await command.ExecuteScalarAsync(cancellationToken);
        return result is long count ? (int)count : 0;
    }

    // FIX 8: check whether a workload_case_results row already exists for this entry (resume safety)
    private async Task<bool> WorkloadCaseResultExistsAsync(
        NpgsqlConnection connection,
        string workloadLabel,
        string outcome,
        CancellationToken cancellationToken)
    {
        await using var command = connection.CreateCommand();
        command.CommandText = """
            SELECT 1
            FROM workload_case_results
            WHERE experiment_run_id = @experimentRunId
              AND workload_label = @workloadLabel
              AND outcome = @outcome
            LIMIT 1;
            """;
        command.Parameters.AddWithValue("experimentRunId", _options.ExperimentRunId);
        command.Parameters.AddWithValue("workloadLabel", workloadLabel);
        command.Parameters.AddWithValue("outcome", outcome);
        var result = await command.ExecuteScalarAsync(cancellationToken);
        return result is not null;
    }

    private async Task InsertFormalEquivalenceCheckAsync(
        NpgsqlConnection connection,
        Guid candidateId,
        string templateFingerprint,
        AdversarialResultDto result,
        CancellationToken cancellationToken)
    {
        await using var command = connection.CreateCommand();
        command.CommandText = """
            INSERT INTO formal_equivalence_checks (
                experiment_run_id, candidate_id, template_fingerprint, method, status,
                supported_fragment, instances_tried, valid_instances, witness, elapsed_ms)
            VALUES (@experimentRunId, @candidateId, @templateFingerprint, 'postgres_adversarial',
                    @status, @supported, @tried, @valid, @witness, @elapsedMs);
            """;
        command.Parameters.AddWithValue("experimentRunId", _options.ExperimentRunId);
        command.Parameters.AddWithValue("candidateId", candidateId);
        command.Parameters.AddWithValue("templateFingerprint", templateFingerprint);
        command.Parameters.AddWithValue("status", result.Status);
        command.Parameters.AddWithValue("supported", result.SupportedFragment);
        command.Parameters.AddWithValue("tried", result.InstancesTried);
        command.Parameters.AddWithValue("valid", result.ValidInstances);
        command.Parameters.Add(new NpgsqlParameter("witness", NpgsqlTypes.NpgsqlDbType.Jsonb)
        {
            Value = result.Witness.ValueKind is JsonValueKind.Undefined or JsonValueKind.Null
                ? DBNull.Value : result.Witness.GetRawText()
        });
        command.Parameters.Add(new NpgsqlParameter("elapsedMs", NpgsqlTypes.NpgsqlDbType.Double)
        {
            Value = result.ElapsedMs.HasValue ? result.ElapsedMs.Value : DBNull.Value
        });
        await command.ExecuteNonQueryAsync(cancellationToken);
    }

    private async Task DemoteWithFallbackAsync(
        NpgsqlConnection connection,
        string templateFingerprint,
        Guid candidateId,
        int batchIndex,
        double cusumStatistic,
        double batchMedianImprovementPct,
        MonitoringStateRow state,
        CancellationToken cancellationToken)
    {
        // FIX 1: monitoring_state update (status='demoted') is NOW inside the same transaction
        // as the candidate status flip, route clear, and demote decision — making demotion atomic
        // and resumable.
        await using var transaction = await connection.BeginTransactionAsync(cancellationToken);

        await SetCandidatePromotionStatusAsync(connection, transaction, candidateId, "monitored", "demoted", cancellationToken);

        await using (var clearRoute = connection.CreateCommand())
        {
            clearRoute.Transaction = transaction;
            clearRoute.CommandText = """
                UPDATE query_templates
                SET current_candidate_id = NULL,
                    updated_at = now()
                WHERE template_fingerprint = @templateFingerprint;
                """;
            clearRoute.Parameters.AddWithValue("templateFingerprint", templateFingerprint);
            await clearRoute.ExecuteNonQueryAsync(cancellationToken);
        }

        await InsertMonitoringDecisionAsync(
            connection,
            transaction,
            templateFingerprint,
            "demote",
            candidateId,
            "cusum_regression_signal",
            batchMedianImprovementPct,
            new
            {
                batch_index = batchIndex,
                cusum_statistic = cusumStatistic,
                mu_ref_pct = state.MuRefPct,
                k_pct = state.KPct,
                h_pct = state.HPct,
                detector = "one_sided_cusum_batch_median_improvement"
            },
            cancellationToken);

        // FIX 1: monitoring_state is updated to 'demoted' inside the transaction
        await UpdateMonitoringStateAsync(connection, candidateId, cusumStatistic, batchIndex, "demoted", cancellationToken, transaction);

        await transaction.CommitAsync(cancellationToken);

        // Events are outside the transaction (non-critical audit trail, post-commit)
        await InsertMonitoringEventAsync(connection, templateFingerprint, candidateId, "demoted", batchIndex,
            new { reason = "cusum_regression_signal" }, cancellationToken);
        await InsertMonitoringEventAsync(connection, templateFingerprint, candidateId, "fallback_restored", batchIndex,
            new { route = "original_query", current_candidate_id = (Guid?)null }, cancellationToken);
    }
}
