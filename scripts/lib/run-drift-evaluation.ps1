# SPDX-License-Identifier: GPL-3.0-or-later
param(
    [ValidateSet("c", "e", "m")]
    [string] $DriftScenario = "m",
    [string] $RunId = "",
    [string] $OutputRoot = "experiment-runs\drift-evaluation",
    [string] $ScaleFactor = "1",
    [int] $Tau = 10,
    [double] $K = 1.0,
    [double] $H = 4.0,
    [int] $BatchPairs = 30,
    [int] $DriftAfterBatch = 3,
    [int] $HorizonBatches = 10,
    [int] $BenchmarkIterations = 9,
    [switch] $Monitoring,
    [switch] $GpuMonitoring,
    [switch] $SkipAnalysis,
    [switch] $PilotMode
)

$ErrorActionPreference = "Stop"

. (Join-Path $PSScriptRoot "monitoring-functions.ps1")

if ($GpuMonitoring -and -not $Monitoring) {
    throw "-GpuMonitoring requires -Monitoring."
}
if ($DriftAfterBatch -lt 1 -or $DriftAfterBatch -ge $HorizonBatches) {
    throw "-DriftAfterBatch must be >= 1 and < -HorizonBatches."
}

if ([string]::IsNullOrWhiteSpace($env:DOCKER_CONFIG)) {
    $localDockerConfig = Join-Path (Get-Location) ".docker"
    New-Item -ItemType Directory -Force -Path $localDockerConfig | Out-Null
    $env:DOCKER_CONFIG = $localDockerConfig
}

if ([string]::IsNullOrWhiteSpace($RunId)) {
    $stamp = Get-Date -Format "yyyyMMdd-HHmmss"
    $prefix = if ($PilotMode) { "drift-pilot" } else { "drift-rules" }
    $RunId = "$prefix-$DriftScenario-$stamp"
}

New-Item -ItemType Directory -Force -Path $OutputRoot | Out-Null
$resolvedOutputRoot = (Resolve-Path -LiteralPath $OutputRoot).Path

# Drift kind:
#   "drop" (families c/e): pre-create both indexes; drop the drifted scenario's index at
#                          the induction point so the rewrite loses its index advantage.
#   "add"  (family m, seeded FILTER rewrite): start with NO shipmode index so the
#          single-scan rewrite wins; ADD a (l_shipmode, l_shipdate) index at the induction
#          point so the baseline's correlated subqueries probe selectively and overtake it.
$seededCandidatesFile = ""
if ($DriftScenario -eq "c") {
    $driftKind = "drop"
    $driftQueryFile = "rw_drift_01c.sql"
    $ncQueryFile = "rw_drift_ncc.sql"
    $driftIndexName = "rw_drift_01_ix"
    $driftIndexDdl = "CREATE INDEX rw_drift_01_ix ON lineitem (l_partkey)"
    $ncIndexDdl = "CREATE INDEX rw_drift_nc_ix ON lineitem (l_suppkey)"
    $manifestFile = "/app/tpch/real-world-drift/real-world-drift-corpus-c.json"
}
elseif ($DriftScenario -eq "e") {
    $driftKind = "drop"
    $driftQueryFile = "rw_drift_01e.sql"
    $ncQueryFile = "rw_drift_nce.sql"
    $driftIndexName = "rw_drift_01_ix"
    $driftIndexDdl = "CREATE INDEX rw_drift_01_ix ON lineitem (l_shipdate, l_quantity)"
    $ncIndexDdl = "CREATE INDEX rw_drift_nc_ix ON lineitem (l_shipdate, l_extendedprice)"
    $manifestFile = "/app/tpch/real-world-drift/real-world-drift-corpus-e.json"
}
else {
    $driftKind = "add"
    $driftQueryFile = "rw_drift_01m.sql"
    $ncQueryFile = "rw_drift_ncm.sql"
    $driftIndexName = "rw_drift_shipmode_ix"
    # Covering index (includes l_extendedprice): post-drift the baseline subqueries become
    # index-only scans and genuinely overtake the single-scan rewrite (candidate slower than
    # baseline, Delta > 0), so the Proposition 2 cumulative-excess bound is non-vacuously
    # exercised rather than only a relative-improvement drop.
    $driftIndexDdl = "CREATE INDEX rw_drift_shipmode_ix ON lineitem (l_shipmode, l_shipdate, l_extendedprice)"
    $ncIndexDdl = ""
    $manifestFile = "/app/tpch/real-world-drift/real-world-drift-corpus-m.json"
    $seededCandidatesFile = "/app/tpch/real-world-drift/real-world-drift-seed.json"
}

function Set-ExperimentHostMetadata {
    try {
        $processor = Get-CimInstance Win32_Processor | Select-Object -First 1
        $computer = Get-CimInstance Win32_ComputerSystem
        $os = Get-CimInstance Win32_OperatingSystem
        $env:HOST_CPU_MODEL = $processor.Name
        $env:HOST_LOGICAL_PROCESSOR_COUNT = [string]($processor.NumberOfLogicalProcessors)
        $env:HOST_TOTAL_MEMORY_BYTES = [string]([int64]$computer.TotalPhysicalMemory)
        $env:HOST_OS_DESCRIPTION = "$($os.Caption) $($os.Version) build $($os.BuildNumber)"
    }
    catch {
        $env:HOST_CPU_MODEL = "unknown"
        $env:HOST_LOGICAL_PROCESSOR_COUNT = "unknown"
        $env:HOST_TOTAL_MEMORY_BYTES = "unknown"
        $env:HOST_OS_DESCRIPTION = "unknown"
    }
    $env:DOCKER_VERSION = (docker version --format "{{.Server.Version}}" 2>$null | Out-String).Trim()
    $env:DOCKER_COMPOSE_VERSION = (docker compose version --short 2>$null | Out-String).Trim()
}

$env:TPCH_SCALE_FACTOR = $ScaleFactor
$env:TPCH_RESULT_RUN_ID = $RunId
$env:TPCH_RESULTS_HOST_PATH = $resolvedOutputRoot
$env:TPCH_QUERIES_PATH = "/app/tpch/real-world-drift/queries"
$env:TPCH_PARAMETERS_PATH = "/app/tpch/real-world-drift/parameters"
$env:TPCH_WORKLOAD_MANIFEST_FILE = $manifestFile
$env:TPCH_OPTIMIZER_PROFILE = "real-world-drift"
$env:TPCH_RUN_HELD_OUT_EVALUATION = "false"
$env:TPCH_ENABLE_RULES = "true"
$env:TPCH_ENABLE_LLM = "false"
$env:TPCH_MAX_LLM_CANDIDATES = "0"
# The drift scenarios are single-digit-millisecond queries; averaging several executions
# per measurement keeps the paired-reward variance under the 0.3 stability guard without
# touching the pinned server config or the activation thresholds (theta/alpha/n_min).
$env:TPCH_BENCHMARK_ITERATIONS = [string]$BenchmarkIterations
$env:TPCH_MIN_PROMOTION_PAIRS = "30"
$env:TPCH_VALIDATION_PARAMETER_SET_LIMIT = "3"
$env:TPCH_CAPTURE_EXPLAIN_PLANS = "true"
$env:TPCH_EQUIVALENCE_TIMEOUT_MS = "900000"
$env:TPCH_EQUIVALENCE_MAX_ROWS_FULL_COMPARE = "1000000"
$env:TPCH_PROMOTION_ALPHA = "0.05"
$env:TPCH_PROMOTION_MIN_IMPROVEMENT_PCT = "2.0"
$env:TPCH_PROMOTION_MAX_CANDIDATE_CV = "0.3"
$env:TPCH_BANDIT_STRATEGY = "thompson"
$env:TPCH_BANDIT_RANDOM_SEED = "12345"
$env:TPCH_BACKGROUND_OPTIMIZER_ROUNDS = "1"
$env:TPCH_BACKGROUND_OPTIMIZER_PARAMETER_LIMIT = "30"
$env:TPCH_MONITORING_K_PCT = [string]$K
$env:TPCH_MONITORING_H_PCT = [string]$H
$env:TPCH_MONITORING_BATCH_PAIRS = [string]$BatchPairs
$env:TPCH_MONITORING_TAU_EXECUTIONS = [string]$Tau
$env:TPCH_SEEDED_CANDIDATES_FILE = $seededCandidatesFile

$composeProfiles = @()
if ($Monitoring -and $GpuMonitoring) {
    $composeProfiles += "gpu-monitoring"
}
$compose = @("compose")
foreach ($profile in $composeProfiles) {
    $compose += @("--profile", $profile)
}
$compose += @("-f", "docker-compose.yml", "-f", "docker-compose.tpch.yml")
if ($Monitoring) {
    $compose += @("-f", "docker-compose.monitoring.yml")
}

function Invoke-DockerCompose {
    param([Parameter(ValueFromRemainingArguments = $true)][string[]] $Arguments)
    $dockerArgs = @($compose + $Arguments)
    & docker @dockerArgs
    if ($LASTEXITCODE -ne 0) {
        throw "docker compose $($Arguments -join ' ') failed with exit code $LASTEXITCODE."
    }
}

function Get-ComposeProjectName {
    if (-not [string]::IsNullOrWhiteSpace($env:COMPOSE_PROJECT_NAME)) {
        return $env:COMPOSE_PROJECT_NAME
    }
    return ((Split-Path -Leaf (Get-Location)).ToLowerInvariant() -replace '[^a-z0-9_-]', '')
}

function Reset-ComposeDataVolumes {
    $projectName = Get-ComposeProjectName
    foreach ($volumeName in @("${projectName}_target-db-data", "${projectName}_metadata-db-data")) {
        $existing = docker volume ls --quiet --filter "name=^$volumeName$"
        if (-not [string]::IsNullOrWhiteSpace($existing)) {
            docker volume rm $volumeName | Out-Null
            if ($LASTEXITCODE -ne 0) {
                throw "docker volume rm $volumeName failed with exit code $LASTEXITCODE."
            }
        }
    }
}

function Invoke-TargetPsql {
    param([string] $Sql)
    $dockerArgs = @($compose + @("exec", "-T", "target-db", "psql", "-U", "postgres", "-d", "tpch", "-v", "ON_ERROR_STOP=1", "-Atc", $Sql))
    $output = & docker @dockerArgs
    if ($LASTEXITCODE -ne 0) {
        throw "target-db psql failed ($Sql) with exit code $LASTEXITCODE."
    }
    return (($output | Out-String).Trim())
}

function Invoke-MetadataPsql {
    param([string] $Sql)
    $dockerArgs = @($compose + @("exec", "-T", "metadata-db", "psql", "-U", "postgres", "-d", "optimizer", "-v", "ON_ERROR_STOP=1", "-Atc", $Sql))
    $output = & docker @dockerArgs
    if ($LASTEXITCODE -ne 0) {
        throw "metadata-db psql failed ($Sql) with exit code $LASTEXITCODE."
    }
    return (($output | Out-String).Trim())
}

# PowerShell 5.1 mangles embedded double quotes in native arguments, so SQL that
# carries JSON literals is delivered via stdin instead of -Atc.
function Invoke-MetadataPsqlStdin {
    param([string] $Sql)
    $dockerArgs = @($compose + @("exec", "-T", "metadata-db", "psql", "-U", "postgres", "-d", "optimizer", "-v", "ON_ERROR_STOP=1", "-f", "-"))
    $output = $Sql | & docker @dockerArgs
    if ($LASTEXITCODE -ne 0) {
        throw "metadata-db psql (stdin) failed with exit code $LASTEXITCODE."
    }
    return (($output | Out-String).Trim())
}

function Invoke-WorkloadRunnerMode {
    param([string] $Mode)
    $env:TPCH_RUNNER_MODE = $Mode
    Invoke-DockerCompose run --rm --no-deps workload-runner
}

Set-ExperimentHostMetadata

$monitoringStartUtc = $null
$monitoringEndUtc = $null
$monitoringMetricsPath = $null
$prometheusUrl = if ($Monitoring) { Get-MonitoringPrometheusBaseUrl } else { $null }

Invoke-DockerCompose build
Invoke-DockerCompose down --remove-orphans
Reset-ComposeDataVolumes

try {
    if ($Monitoring) {
        Invoke-DockerCompose up -d --wait cadvisor node-exporter prometheus grafana
        $monitoringStartUtc = (Get-Date).ToUniversalTime()
    }

    Invoke-DockerCompose up -d --wait target-db metadata-db
    Invoke-DockerCompose run --rm data-loader

    if ($driftKind -eq "drop") {
        Write-Host "Creating drift scenario indexes (drop-kind drift)."
        Invoke-TargetPsql -Sql $driftIndexDdl | Out-Null
        Invoke-TargetPsql -Sql $ncIndexDdl | Out-Null
    }
    else {
        # add-kind drift (family m): the rewrite must win at activation, so ensure NO
        # shipmode index exists yet; it is ADDED at the induction point.
        Write-Host "Add-kind drift: ensuring no shipmode index exists before activation."
        Invoke-TargetPsql -Sql "DROP INDEX IF EXISTS $driftIndexName" | Out-Null
    }
    # VACUUM (not just ANALYZE) sets the visibility map and refreshes stats on the freshly
    # bulk-loaded table; standard maintenance, no server-config change.
    Invoke-TargetPsql -Sql "VACUUM (ANALYZE) lineitem" | Out-Null

    Invoke-DockerCompose up -d --wait rewrite-service

    Write-Host "Activation phase (controlled, rules-only)."
    Invoke-WorkloadRunnerMode -Mode "controlled"

    $promotedCount = [int](Invoke-MetadataPsql -Sql "SELECT count(1) FROM candidates WHERE promotion_status = 'promoted'")
    if ($promotedCount -ne 2) {
        $abortDetails = '{"reason":"activation_failed","promoted_count":' + $promotedCount + '}'
        $safeRunId = $RunId.Replace("'", "''")
        Invoke-MetadataPsqlStdin -Sql "INSERT INTO monitoring_events (experiment_run_id, template_fingerprint, event_type, details) VALUES ('$safeRunId', 'n/a', 'run_aborted', '$abortDetails'::jsonb);" | Out-Null
        throw "Activation phase confirmed $promotedCount of 2 candidates; drift run aborted (recorded as run_aborted). Iterate the scenario via the pilot gate."
    }

    Write-Host "Starting post-activation monitoring."
    Invoke-WorkloadRunnerMode -Mode "monitor-start"

    $driftFingerprint = Invoke-MetadataPsql -Sql "SELECT template_fingerprint FROM workload_case_results WHERE experiment_run_id = '$RunId' AND query_file = '$driftQueryFile' AND template_fingerprint IS NOT NULL ORDER BY started_at DESC LIMIT 1"
    if ([string]::IsNullOrWhiteSpace($driftFingerprint)) {
        throw "Could not resolve the drift template fingerprint for $driftQueryFile."
    }
    $driftCandidateId = Invoke-MetadataPsql -Sql "SELECT candidate_id::text FROM monitoring_state WHERE experiment_run_id = '$RunId' AND template_fingerprint = '$driftFingerprint'"

    for ($tick = 1; $tick -le $HorizonBatches; $tick++) {
        Write-Host "Monitoring tick $tick of $HorizonBatches."
        Invoke-WorkloadRunnerMode -Mode "monitor-batch"

        if ($tick -eq $DriftAfterBatch) {
            if ($driftKind -eq "drop") {
                $inducedChange = "DROP INDEX IF EXISTS $driftIndexName"
                Write-Host "Inducing drift after batch ${tick}: dropping index $driftIndexName."
            }
            else {
                $inducedChange = $driftIndexDdl
                Write-Host "Inducing drift after batch ${tick}: adding index $driftIndexName."
            }
            Invoke-TargetPsql -Sql $inducedChange | Out-Null
            Invoke-TargetPsql -Sql "ANALYZE lineitem" | Out-Null
            $details = [ordered]@{
                induced_change = $inducedChange
                drift_kind = $driftKind
                index_name = $driftIndexName
                index_ddl = $driftIndexDdl
                batch_index = $tick
                induced_by = "scripts/lib/run-drift-evaluation.ps1"
                timestamp_utc = (Get-Date).ToUniversalTime().ToString("o")
            }
            $detailsJson = ($details | ConvertTo-Json -Compress).Replace("'", "''")
            Invoke-MetadataPsqlStdin -Sql "INSERT INTO monitoring_events (experiment_run_id, template_fingerprint, candidate_id, event_type, batch_index, details) VALUES ('$RunId', '$driftFingerprint', '$driftCandidateId', 'drift_induced', $tick, '$detailsJson'::jsonb);" | Out-Null
        }
    }

    Write-Host "Completing monitoring (negative control monitor_ok)."
    Invoke-WorkloadRunnerMode -Mode "monitor-complete"
    Write-Host "Revalidating the demoted candidate back to the pool."
    Invoke-WorkloadRunnerMode -Mode "monitor-revalidate"

    Invoke-DockerCompose run --rm tpch-results-exporter

    $exportDirectory = Join-Path $resolvedOutputRoot $RunId
    New-Item -ItemType Directory -Force -Path $exportDirectory | Out-Null

    if ($Monitoring) {
        $monitoringEndUtc = (Get-Date).ToUniversalTime()
        & (Join-Path $PSScriptRoot "export-monitoring-window.ps1") -OutputDirectory $exportDirectory -StartUtc $monitoringStartUtc -EndUtc $monitoringEndUtc -PrometheusBaseUrl $prometheusUrl -ExternalPowerCsv ""
        if ($LASTEXITCODE -ne 0) {
            throw "Drift monitoring export failed with exit code $LASTEXITCODE."
        }
        $monitoringMetricsPath = "metrics"
    }

    $runManifest = [ordered]@{
        created_at = (Get-Date).ToUniversalTime().ToString("o")
        run_id = $RunId
        corpus = "real-world-drift"
        candidate_source = if ($DriftScenario -eq "m") { "seeded" } else { "rule" }
        drift_scenario_family = $DriftScenario
        drift_kind = $driftKind
        seeded_candidates_file = $seededCandidatesFile
        drift_query_file = $driftQueryFile
        negative_control_query_file = $ncQueryFile
        drift_index_name = $driftIndexName
        drift_index_ddl = $driftIndexDdl
        negative_control_index_ddl = $ncIndexDdl
        drift_after_batch = $DriftAfterBatch
        horizon_batches = $HorizonBatches
        monitoring_tau_executions = $Tau
        monitoring_k_pct = $K
        monitoring_h_pct = $H
        monitoring_batch_pairs = $BatchPairs
        benchmark_iterations = $BenchmarkIterations
        benchmark_iterations_note = "drift scenarios are single-digit-ms; iterations averaged per measurement to control reward variance under the 0.3 stability guard; server config and theta/alpha/n_min unchanged"
        monitoring_period_unit = "workload executions (tau routed executions per batch tick)"
        pilot_mode = [bool]$PilotMode
        scale_factor = $ScaleFactor
        model = $null
        workload_manifest_file = $env:TPCH_WORKLOAD_MANIFEST_FILE
        minimum_promotion_pairs = $env:TPCH_MIN_PROMOTION_PAIRS
        promotion_alpha = $env:TPCH_PROMOTION_ALPHA
        promotion_min_improvement_pct = $env:TPCH_PROMOTION_MIN_IMPROVEMENT_PCT
        promotion_max_candidate_cv = $env:TPCH_PROMOTION_MAX_CANDIDATE_CV
        capture_explain_plans = $env:TPCH_CAPTURE_EXPLAIN_PLANS
        docker_version = $env:DOCKER_VERSION
        docker_compose_version = $env:DOCKER_COMPOSE_VERSION
        host_cpu_model = $env:HOST_CPU_MODEL
        host_logical_processor_count = $env:HOST_LOGICAL_PROCESSOR_COUNT
        host_total_memory_bytes = $env:HOST_TOTAL_MEMORY_BYTES
        host_os_description = $env:HOST_OS_DESCRIPTION
        monitoring_enabled = [bool]$Monitoring
        monitoring_metrics_path = $monitoringMetricsPath
    }
    $runManifest | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $exportDirectory "manifest.json") -Encoding UTF8

    if (-not $SkipAnalysis) {
        & (Join-Path $PSScriptRoot "analyze-results.ps1") -InputDirectory $exportDirectory -Alpha ([double]$env:TPCH_PROMOTION_ALPHA) -ImprovementThresholdPct ([double]$env:TPCH_PROMOTION_MIN_IMPROVEMENT_PCT)
        if ($LASTEXITCODE -ne 0) {
            throw "Drift post-hoc analysis failed with exit code $LASTEXITCODE."
        }
    }

    if ($PilotMode) {
        $batchCsv = Join-Path $exportDirectory "remeasurement_batches.csv"
        $reportLines = @("# Drift Pilot Report ($RunId)", "")
        if (Test-Path $batchCsv) {
            $batches = @(Import-Csv $batchCsv)
            $stateCsv = Join-Path $exportDirectory "monitoring_state.csv"
            $states = @(Import-Csv $stateCsv)
            $driftState = $states | Where-Object { $_.template_fingerprint -eq $driftFingerprint } | Select-Object -First 1
            $driftBatches = @($batches | Where-Object { $_.template_fingerprint -eq $driftFingerprint } | Sort-Object { [int]$_.batch_index })
            # PostgreSQL \copy CSV renders booleans as 't'/'f'; treat anything but t/true as not-degraded.
            $postDrift = @($driftBatches | Where-Object { [int]$_.batch_index -gt $DriftAfterBatch -and $_.degraded -ne "t" -and $_.degraded -ne "true" })
            $muRef = [double]$driftState.mu_ref_pct
            $gateActivation = ($null -ne $driftState)
            $gateDetectable = ($postDrift.Count -gt 0) -and (@($postDrift | Where-Object { [double]$_.batch_median_improvement_pct -lt ($muRef - 2 * $K) }).Count -gt 0)
            $gateNegativeDelta = (@($postDrift | Where-Object { [double]$_.candidate_median_ms -gt [double]$_.baseline_median_ms }).Count -gt 0)
            $reportLines += "Scenario family: $DriftScenario"
            $reportLines += "Gate 1 (activation succeeded, mu_ref recorded): $gateActivation (mu_ref=$muRef)"
            $reportLines += "Gate 2 (post-drift batch median improvement < mu_ref - 2k, CUSUM will fire): $gateDetectable"
            $reportLines += "Gate 3 (stretch: rewrite genuinely slower than baseline post-drift, Delta > 0): $gateNegativeDelta"
            $reportLines += ""
            $reportLines += "Decision rule: use family c for the recorded run if Gates 1-3 all hold on family c;"
            $reportLines += "otherwise use the family whose Gates 1-2 hold (family e is expected to satisfy 1-2"
            $reportLines += "with Delta ~ 0, which is honestly reportable)."
        }
        else {
            $reportLines += "remeasurement_batches.csv missing; pilot inconclusive - inspect runner logs."
        }
        [System.IO.File]::WriteAllText((Join-Path $exportDirectory "drift-pilot-report.md"), (($reportLines -join "`n") + "`n"), (New-Object System.Text.UTF8Encoding $false))
        Write-Host "Pilot report written to $exportDirectory\drift-pilot-report.md"
    }

    Write-Host "Drift evaluation exports written to $exportDirectory"
}
finally {
    docker @compose down --remove-orphans
    if ($LASTEXITCODE -ne 0) {
        Write-Warning "docker compose down failed with exit code $LASTEXITCODE."
    }
    Reset-ComposeDataVolumes
    Remove-Item Env:TPCH_RUNNER_MODE -ErrorAction SilentlyContinue
}
