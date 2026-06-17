# SPDX-License-Identifier: GPL-3.0-or-later
# B2 (review item R5+): re-measure the explicit-join confirmations under a raised
# join_collapse_limit / from_collapse_limit to test whether the wins are a collapse-limit
# artifact. Measure-recorded mode (no generation, no activation): each recorded explicit-join
# confirmed candidate is re-measured vs its baseline with the target-db collapse limits set to
# -CollapseLimit. Run at 8 (control) and 12/16 (treatment) and compare. New run IDs; nothing
# existing is modified.
param(
    [string] $SourceRunId = "job-imdb-mixed-20260523-101959",
    [int] $CollapseLimit = 12
)

$ErrorActionPreference = "Stop"
Import-Module (Join-Path $PSScriptRoot "lib\ExperimentRun.psm1") -Force

$repositoryRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..")).Path
$sourceRun = Join-Path $repositoryRoot "experiment-runs\job-imdb-evaluation\$SourceRunId"
$snapshotRoot = Join-Path $sourceRun "workload-snapshot"
foreach ($required in @($sourceRun, $snapshotRoot)) {
    if (-not (Test-Path -LiteralPath $required)) { throw "Required source path not found: $required" }
}

$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$runId = "job-imdb-collapse$CollapseLimit-$stamp"

# --- Select the explicit-join confirmations (promoted rule:implicit_to_explicit_join) ---
$candidates = Import-Csv (Join-Path $sourceRun "candidates.csv")
$invocations = Import-Csv (Join-Path $sourceRun "invocations.csv")
$invocationLookup = @{}
foreach ($invocation in $invocations) {
    $invocationLookup[$invocation.id] = $invocation.generation_parameters | ConvertFrom-Json
}
$selected = @()
foreach ($candidate in $candidates) {
    if ($candidate.promotion_status -eq "promoted" -and $candidate.source_detail -eq "rule:implicit_to_explicit_join") {
        $selected += $candidate
    }
}
$selected = @($selected | Sort-Object id)
Write-Host "Explicit-join confirmed candidates in ${SourceRunId}: $($selected.Count) (collapse-limit sweep at $CollapseLimit)."

# --- Stage replay workload ---
$stagingRoot = Join-Path $repositoryRoot "benchmark-data\job-imdb\collapse-workload-$runId"
New-Item -ItemType Directory -Force -Path (Join-Path $stagingRoot "queries") | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $stagingRoot "parameters") | Out-Null
$entries = @()
$sampledIds = @()
foreach ($candidate in $selected) {
    $generation = $invocationLookup[$candidate.invocation_id]
    if ($null -eq $generation) { throw "No invocation metadata for candidate $($candidate.id)." }
    $queryFile = $generation.query_file
    $parameterFile = $generation.search_parameter_file
    Copy-Item -LiteralPath (Join-Path $snapshotRoot "queries\$queryFile") -Destination (Join-Path $stagingRoot "queries\$queryFile") -Force
    Copy-Item -LiteralPath (Join-Path $snapshotRoot "parameters\$parameterFile") -Destination (Join-Path $stagingRoot "parameters\$parameterFile") -Force
    $sampledIds += $candidate.id
    $entries += [ordered]@{
        workload_label = "collapse$($CollapseLimit)_$($generation.workload_label)_$($candidate.id.Substring(0, 8))"
        query_file = $queryFile
        parameter_file = $parameterFile
        candidate_sql = $candidate.sql_text
        source_type = $candidate.source_type
        source_detail = $candidate.source_detail
        provenance_run_id = $SourceRunId
        provenance_candidate_id = $candidate.id
    }
}
ConvertTo-Json -InputObject $entries -Depth 4 | Set-Content -LiteralPath (Join-Path $stagingRoot "recorded-candidates.json") -Encoding UTF8

$derivation = [ordered]@{
    source_run_id = $SourceRunId
    criterion = "promotion_status = promoted AND source_detail = rule:implicit_to_explicit_join"
    explicit_join_confirmed_count = $selected.Count
    join_collapse_limit = $CollapseLimit
    from_collapse_limit = $CollapseLimit
    sampled_candidate_ids = $sampledIds
    derived_at = (Get-Date).ToUniversalTime().ToString("o")
}
ConvertTo-Json -InputObject $derivation -Depth 4 | Set-Content -LiteralPath (Join-Path $stagingRoot "collapse-sweep-derivation.json") -Encoding UTF8

# --- Compose override raising the collapse limits on target-db ---
$overridePath = Join-Path $repositoryRoot "docker-compose.collapse-override.yml"
@"
services:
  target-db:
    command: postgres -c config_file=/etc/postgresql/postgresql.conf -c join_collapse_limit=$CollapseLimit -c from_collapse_limit=$CollapseLimit
"@ | Set-Content -LiteralPath $overridePath -Encoding UTF8

if ([string]::IsNullOrWhiteSpace($env:DOCKER_CONFIG)) {
    $localDockerConfig = Join-Path $repositoryRoot ".docker"
    New-Item -ItemType Directory -Force -Path $localDockerConfig | Out-Null
    $env:DOCKER_CONFIG = $localDockerConfig
}
$outputRoot = Join-Path $repositoryRoot "experiment-runs\job-imdb-evaluation"
New-Item -ItemType Directory -Force -Path $outputRoot | Out-Null

$env:JOB_IMDB_RESULT_RUN_ID = $runId
$env:JOB_IMDB_RESULTS_HOST_PATH = $outputRoot
$env:JOB_IMDB_WORKLOAD_HOST_PATH = $stagingRoot
$env:JOB_IMDB_WORKLOAD_MANIFEST_FILE = "/app/job-imdb/recorded-candidates.json"
$env:JOB_IMDB_RUNNER_MODE = "measure-recorded"
$env:JOB_IMDB_RECORDED_CANDIDATES_FILE = "/app/job-imdb/recorded-candidates.json"
$env:JOB_IMDB_ENABLE_RULES = "false"
$env:JOB_IMDB_ENABLE_LLM = "false"
$env:JOB_IMDB_MAX_LLM_CANDIDATES = "0"
$env:JOB_IMDB_RUN_HELD_OUT_EVALUATION = "false"
$env:JOB_IMDB_OPTIMIZER_PROFILE = "job-imdb"
$env:JOB_IMDB_MIN_PROMOTION_PAIRS = "30"
$env:JOB_IMDB_CAPTURE_EXPLAIN_PLANS = "true"
$env:JOB_IMDB_SKIP_TARGET_LOAD = "false"

$compose = @("compose", "-f", "docker-compose.yml", "-f", "docker-compose.job-imdb.yml", "-f", "docker-compose.collapse-override.yml")
function Invoke-DockerCompose {
    param([Parameter(ValueFromRemainingArguments = $true)][string[]] $Arguments)
    & docker @($compose + $Arguments)
    if ($LASTEXITCODE -ne 0) { throw "docker compose $($Arguments -join ' ') failed with exit code $LASTEXITCODE." }
}
function Get-ComposeProjectName {
    if (-not [string]::IsNullOrWhiteSpace($env:COMPOSE_PROJECT_NAME)) { return $env:COMPOSE_PROJECT_NAME }
    return ((Split-Path -Leaf (Get-Location)).ToLowerInvariant() -replace '[^a-z0-9_-]', '')
}
function Reset-ComposeMetadataDataVolume {
    $volumeName = "$(Get-ComposeProjectName)_metadata-db-data"
    $existing = docker volume ls --quiet --filter "name=^$volumeName$"
    if (-not [string]::IsNullOrWhiteSpace($existing)) { docker volume rm $volumeName | Out-Null }
}

Push-Location -LiteralPath $repositoryRoot
try {
    Invoke-DockerCompose build
    Invoke-DockerCompose down --remove-orphans
    Reset-ComposeMetadataDataVolume
    Invoke-DockerCompose up -d --wait target-db metadata-db

    # confirm the collapse limit is actually in force
    $gucArgs = @($compose + @("exec", "-T", "target-db", "psql", "-U", "postgres", "-d", "tpch", "-Atc", "SHOW join_collapse_limit"))
    $activeLimit = ((& docker @gucArgs | Out-String).Trim())
    Write-Host "target-db join_collapse_limit in force: $activeLimit (expected $CollapseLimit)."
    if ($activeLimit -ne [string]$CollapseLimit) { throw "Collapse limit override not in force ($activeLimit != $CollapseLimit)." }

    $tableCountSql = "SELECT count(1) FROM information_schema.tables WHERE table_schema = 'public' AND table_name IN ('aka_name','aka_title','cast_info','char_name','comp_cast_type','company_name','company_type','complete_cast','info_type','keyword','kind_type','link_type','movie_companies','movie_info','movie_info_idx','movie_keyword','movie_link','name','person_info','role_type','title')"
    $tcArgs = @($compose + @("exec", "-T", "target-db", "psql", "-U", "postgres", "-d", "tpch", "-Atc", $tableCountSql))
    $seededTables = [int]((& docker @tcArgs | Out-String).Trim())
    if ($seededTables -eq 21) { Write-Host "Reusing seeded JOB/IMDB target database; skipping CSV load."; $env:JOB_IMDB_SKIP_TARGET_LOAD = "true" }
    elseif ($seededTables -ne 0) { throw "Target database contains $seededTables of 21 JOB/IMDB tables; refusing to proceed." }

    Invoke-DockerCompose run --rm data-loader
    Invoke-DockerCompose up -d --wait rewrite-service
    Invoke-DockerCompose run --rm --no-deps workload-runner
    Invoke-DockerCompose run --rm job-imdb-results-exporter

    $exportDirectory = Join-Path $outputRoot $runId
    New-Item -ItemType Directory -Force -Path $exportDirectory | Out-Null
    Copy-Item -LiteralPath (Join-Path $stagingRoot "collapse-sweep-derivation.json") -Destination (Join-Path $exportDirectory "collapse-sweep-derivation.json") -Force
    Copy-Item -LiteralPath (Join-Path $stagingRoot "recorded-candidates.json") -Destination (Join-Path $exportDirectory "recorded-candidates.json") -Force
    $runManifest = [ordered]@{
        created_at = (Get-Date).ToUniversalTime().ToString("o")
        run_id = $runId
        corpus = "job-imdb-collapse-sweep"
        mode = "measure-recorded"
        source_run_id = $SourceRunId
        join_collapse_limit = $CollapseLimit
        from_collapse_limit = $CollapseLimit
        explicit_join_confirmed_count = $selected.Count
        pairs_per_candidate = 30
        promotion_disabled = $true
        model = $null
    }
    $runManifest | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $exportDirectory "manifest.json") -Encoding UTF8

    # Per-candidate improvement + would-satisfy from the export.
    $caseResults = Import-Csv (Join-Path $exportDirectory "workload_case_results.csv")
    $remained = 0; $measured = 0
    $lines = @("# Collapse-Limit Sweep (limit=$CollapseLimit, run $runId)", "")
    $lines += "| Workload | Improvement % | Would satisfy (effect+test)? |"
    $lines += "| --- | --- | --- |"
    foreach ($cr in $caseResults) {
        if ($cr.outcome -ne "measured_recorded_candidate") { continue }
        $measured++
        $details = $cr.details | ConvertFrom-Json
        $imp = $details.stage_details.evaluation.improvementPct
        $sat = $details.stage_details.evaluation.promoted
        if ($sat -eq $true) { $remained++ }
        $lines += "| $($cr.workload_label) | $([math]::Round([double]$imp,2)) | $sat |"
    }
    $lines += ""
    $lines += "At join_collapse_limit = $CollapseLimit, $remained of $measured explicit-join candidates still satisfy the effect (>=2%) + test constraints."
    [System.IO.File]::WriteAllText((Join-Path $exportDirectory "collapse_sweep_summary.md"), (($lines -join "`n") + "`n"), (New-Object System.Text.UTF8Encoding $false))
    Write-Host "At limit $CollapseLimit, $remained of $measured explicit-join candidates remain confirmed (effect+test)."

    New-RawRunDataBundle -RunId $runId -ExportDirectory $exportDirectory -Corpus "job-imdb-collapse-sweep" -Model "none-replay-measurement"
}
finally {
    docker @compose down --remove-orphans | Out-Null
    Reset-ComposeMetadataDataVolume
    Remove-Item -LiteralPath $overridePath -ErrorAction SilentlyContinue
    foreach ($name in @("JOB_IMDB_RUNNER_MODE", "JOB_IMDB_RECORDED_CANDIDATES_FILE")) { [System.Environment]::SetEnvironmentVariable($name, $null) }
    Pop-Location
}
