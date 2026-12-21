# SPDX-License-Identifier: GPL-3.0-or-later
#
# Short DuckDB target-engine validation run -- NOT a full experiment campaign.
#
# Brings the optimizer up with the *target database being optimized* set to an embedded,
# read-only DuckDB TPC-H file (the metadata store stays PostgreSQL) and validates the core
# loop end-to-end on DuckDB in two phases:
#   * Phase A (read path): the controlled TPC-H baseline corpus -- schema introspection and
#     paired baseline benchmarking on DuckDB.
#   * Phase B (rewrite path, opt-in via -WithSeededEquivalence): seeded equivalent rewrites for
#     q01/q06 -- candidate wrapping, empirical equivalence validation *on DuckDB*, and paired
#     candidate benchmarking. This exercises the part of the seam the stock rule corpus cannot
#     (those queries trigger no rewrite rules on any engine), so a hand-written equivalent
#     rewrite drives the equivalence path. Phase B requires the parameterized TPC-H corpus
#     (benchmark-data/tpch/sf<SF>/{queries,parameters}-parameterized), so it is opt-in.
# Both phases use light settings (1 benchmark iteration, 1 optimizer round). The adversarial
# gate is off (it degrades to UNSUPPORTED on DuckDB).
#
# Prereqs: Docker + Docker Compose v2. First run builds the images and generates TPC-H SF1
# (into both PostgreSQL, for corpus artifacts, and DuckDB) -- expect ~15-25 minutes.
#
# Usage:
#   pwsh scripts/reproduction/duckdb/run-duckdb-smoke.ps1                         # Phase A (read path) on SF1
#   pwsh scripts/reproduction/duckdb/run-duckdb-smoke.ps1 -ForceGenerate          # rebuild TPC-H artifacts + DuckDB file
#   pwsh scripts/reproduction/duckdb/run-duckdb-smoke.ps1 -WithSeededEquivalence  # also run Phase B (rewrite path)
#
# This does NOT commit anything and does NOT touch experiment-runs/.

param(
    [string] $ScaleFactor = "1",
    [switch] $ForceGenerate,
    [switch] $WithSeededEquivalence
)

# Note: docker compose writes normal progress to stderr. Under "Stop", Windows PowerShell wraps
# each native stderr line as a terminating NativeCommandError, which would abort the script even
# though docker is succeeding. We keep "Continue" and gate on $LASTEXITCODE (Invoke-Compose throws
# on a non-zero exit), so only real docker failures stop the run.
$ErrorActionPreference = "Continue"
$repoRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..\..\..") -ErrorAction Stop).Path
Push-Location -LiteralPath $repoRoot -ErrorAction Stop
try {
    $composeFiles = @(
        "-f", "docker-compose.yml",
        "-f", "docker-compose.tpch.yml",
        "-f", "docker-compose.duckdb.yml"
    )

    $env:TPCH_SCALE_FACTOR = $ScaleFactor
    if ($ForceGenerate) { $env:TPCH_FORCE_GENERATE = "true" }

    # Short, deterministic, rules-only core-loop settings (no LLM, single iteration/round).
    $env:TPCH_ENABLE_RULES = "true"
    $env:TPCH_ENABLE_LLM = "false"
    $env:TPCH_BENCHMARK_ITERATIONS = "1"
    $env:TPCH_BACKGROUND_OPTIMIZER_ROUNDS = "1"
    $env:TPCH_VALIDATION_PARAMETER_SET_LIMIT = "2"
    $env:TPCH_CAPTURE_EXPLAIN_PLANS = "false"      # EXPLAIN is Postgres-only; off for DuckDB
    $env:TPCH_ADVERSARIAL_GATE_ENABLED = "false"   # gate degrades to UNSUPPORTED on DuckDB
    $env:TPCH_RESULT_RUN_ID = "duckdb-smoke"

    function Invoke-Compose {
        param([string[]] $ComposeArgs)
        & docker compose @composeFiles @ComposeArgs
        if ($LASTEXITCODE -ne 0) {
            throw "docker compose $($ComposeArgs -join ' ') failed with exit code $LASTEXITCODE."
        }
    }

    Write-Host "==> [1/7] Building images (duckdb-loader, rewrite-service, workload-runner, tpch prep)..."
    Invoke-Compose @("build", "tpch-generator", "data-loader", "duckdb-loader", "rewrite-service", "workload-runner")

    Write-Host "==> [2/7] Starting PostgreSQL services (target-db is used only to produce corpus artifacts)..."
    Invoke-Compose @("up", "-d", "--wait", "target-db", "metadata-db")

    Write-Host "==> [3/7] Generating TPC-H SF$ScaleFactor corpus artifacts (queries/parameters/manifest)..."
    Invoke-Compose @("run", "--rm", "tpch-generator")

    Write-Host "==> [4/7] Applying optimizer metadata schema to metadata-db..."
    Invoke-Compose @("run", "--rm", "data-loader")

    Write-Host "==> [5/7] Building the read-only DuckDB TPC-H target file..."
    Invoke-Compose @("run", "--rm", "duckdb-loader")

    Write-Host "==> [6/7] Phase A (read path): controlled TPC-H baseline corpus on DuckDB..."
    Invoke-Compose @("up", "-d", "--wait", "rewrite-service")
    Invoke-Compose @("run", "--rm", "--no-deps", "workload-runner")

    if ($WithSeededEquivalence) {
        Write-Host "==> [7/7] Phase B (rewrite path): seeded equivalent rewrites validated + benchmarked on DuckDB..."
        # Seeded equivalent rewrites for q01/q06 (mounted at /app/duckdb-validation by the duckdb
        # override) drive candidate wrapping, empirical equivalence on DuckDB, and paired benchmarking.
        $env:TPCH_WORKLOAD_MANIFEST_FILE = "/app/duckdb-validation/duckdb-seeded-manifest.json"
        $env:TPCH_SEEDED_CANDIDATES_FILE = "/app/duckdb-validation/duckdb-seeded-candidates.json"
        $env:TPCH_QUERIES_PATH = "/app/tpch/queries-parameterized"
        $env:TPCH_PARAMETERS_PATH = "/app/tpch/parameters-parameterized"
        $env:TPCH_RESULT_RUN_ID = "duckdb-smoke-seeded"
        Invoke-Compose @("run", "--rm", "--no-deps", "workload-runner")
    }
    else {
        Write-Host "==> [7/7] Phase B (rewrite path): skipped (pass -WithSeededEquivalence to run; needs the parameterized TPC-H corpus)."
    }

    Write-Host ""
    Write-Host "DuckDB smoke run complete. Inspect results with:"
    Write-Host "  docker compose $($composeFiles -join ' ') run --rm tpch-results-exporter"
    Write-Host "  (or query metadata-db: workload_case_results for run_id IN ('duckdb-smoke','duckdb-smoke-seeded'))"
}
finally {
    Pop-Location
}
