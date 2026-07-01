// SPDX-License-Identifier: GPL-3.0-or-later
using System.Data.Common;
using System.Text.RegularExpressions;
using DuckDB.NET.Data;
using Npgsql;

namespace QueryOptimizer.WorkloadRunner;

/// <summary>
/// Target-engine seam for the .NET runner. The optimizer's *metadata* store is always PostgreSQL
/// (opened with Npgsql elsewhere); only the *target* database being optimized is polymorphic. This
/// factory opens the target as either Npgsql or an embedded read-only DuckDB connection, and the
/// companion <see cref="TargetSql"/> handles per-engine parameter binding ($N canonical form).
/// </summary>
internal static class TargetConnections
{
    public static async Task<DbConnection> OpenTargetAsync(
        string engine, string connectionString, CancellationToken cancellationToken)
    {
        var isDuckDb = string.Equals(engine, "duckdb", StringComparison.OrdinalIgnoreCase);
        Exception? lastError = null;
        for (var attempt = 1; attempt <= 30; attempt++)
        {
            try
            {
                DbConnection connection = isDuckDb
                    ? new DuckDBConnection(DuckDbConnectionString(connectionString))
                    : new NpgsqlConnection(connectionString);
                await connection.OpenAsync(cancellationToken);
                return connection;
            }
            catch (Exception ex) when (attempt < 30)
            {
                lastError = ex;
                await Task.Delay(TimeSpan.FromSeconds(1), cancellationToken);
            }
        }

        throw new InvalidOperationException($"Could not connect to target engine '{engine}'.", lastError);
    }

    private static string DuckDbConnectionString(string connectionString)
    {
        // Accept either a bare file path or an already-formed DuckDB.NET connection string.
        if (connectionString.Contains('=', StringComparison.Ordinal))
        {
            return connectionString;
        }
        // Embedded, read-only: multiple processes (rewrite-service + runner) open the same file.
        return $"DataSource={connectionString};ACCESS_MODE=READ_ONLY";
    }
}

/// <summary>Per-engine SQL/parameter adaptation for the canonical $N placeholder convention.</summary>
internal static partial class TargetSql
{
    [GeneratedRegex(@"\$(\d+)")]
    private static partial Regex ParameterPattern();

    public static bool IsDuckDb(string engine) =>
        string.Equals(engine, "duckdb", StringComparison.OrdinalIgnoreCase);

    /// <summary>Rewrite $N placeholders to the engine's driver form (Npgsql @pN; DuckDB keeps $N).</summary>
    public static string Rewrite(string engine, string sql) =>
        IsDuckDb(engine) ? sql : ParameterPattern().Replace(sql, m => "@p" + m.Groups[1].Value);
}
