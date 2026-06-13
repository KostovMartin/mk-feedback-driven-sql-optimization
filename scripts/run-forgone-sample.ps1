# SPDX-License-Identifier: GPL-3.0-or-later
param(
    [string] $SourceRunId = "job-imdb-mixed-20260523-101959",
    [int] $Seed = 424242,
    [int] $SampleSize = 20,
    [string] $DataPath = "data\job-imdb"
)

$ErrorActionPreference = "Stop"

Import-Module (Join-Path $PSScriptRoot "lib\ExperimentRun.psm1") -Force

$repositoryRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..")).Path
$sourceRun = Join-Path $repositoryRoot "experiment-runs\job-imdb-evaluation\$SourceRunId"
$snapshotRoot = Join-Path $sourceRun "workload-snapshot"
foreach ($required in @($sourceRun, $snapshotRoot)) {
    if (-not (Test-Path -LiteralPath $required)) {
        throw "Required source path not found: $required"
    }
}

$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$runId = "job-imdb-forgone-$stamp"

# --- Derive the never-measured validated set (resolves 124 vs 121) ---
$candidates = Import-Csv (Join-Path $sourceRun "candidates.csv")
$invocations = Import-Csv (Join-Path $sourceRun "invocations.csv")
$invocationLookup = @{}
foreach ($invocation in $invocations) {
    $generation = $invocation.generation_parameters | ConvertFrom-Json
    $invocationLookup[$invocation.id] = $generation
}

$neverMeasured = @()
foreach ($candidate in $candidates) {
    if ($candidate.semantic_status -eq "validated" -and [int]$candidate.benchmark_runs -eq 0) {
        $neverMeasured += $candidate
    }
}
$neverMeasured = @($neverMeasured | Sort-Object id)
Write-Host "Never-measured validated candidates in ${SourceRunId}: $($neverMeasured.Count) (manuscript said 124; report this derived count verbatim)."

# Seeded Fisher-Yates over the id-sorted list.
$random = [System.Random]::new($Seed)
$pool = @($neverMeasured)
for ($i = $pool.Count - 1; $i -gt 0; $i--) {
    $j = $random.Next($i + 1)
    $swap = $pool[$i]; $pool[$i] = $pool[$j]; $pool[$j] = $swap
}
$sample = @($pool | Select-Object -First ([Math]::Min($SampleSize, $pool.Count)))

# --- Stage replay workload ---
$stagingRoot = Join-Path $repositoryRoot "benchmark-data\job-imdb\forgone-workload-$runId"
New-Item -ItemType Directory -Force -Path (Join-Path $stagingRoot "queries") | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $stagingRoot "parameters") | Out-Null

$entries = @()
$sampledIds = @()
foreach ($candidate in $sample) {
    $generation = $invocationLookup[$candidate.invocation_id]
    if ($null -eq $generation) {
        throw "No invocation metadata for candidate $($candidate.id)."
    }
    $queryFile = $generation.query_file
    $parameterFile = $generation.search_parameter_file
    Copy-Item -LiteralPath (Join-Path $snapshotRoot "queries\$queryFile") -Destination (Join-Path $stagingRoot "queries\$queryFile") -Force
    Copy-Item -LiteralPath (Join-Path $snapshotRoot "parameters\$parameterFile") -Destination (Join-Path $stagingRoot "parameters\$parameterFile") -Force
    $sampledIds += $candidate.id
    $entries += [ordered]@{
        workload_label = "forgone_$($generation.workload_label)_$($candidate.id.Substring(0, 8))"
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
    criterion = "semantic_status = validated AND benchmark_runs = 0 in the source run export"
    never_measured_validated_count = $neverMeasured.Count
    seed = $Seed
    sampling = "Fisher-Yates over the candidate-id-sorted list, System.Random($Seed)"
    sample_size = $sample.Count
    sampled_candidate_ids = $sampledIds
    derived_at = (Get-Date).ToUniversalTime().ToString("o")
}
ConvertTo-Json -InputObject $derivation -Depth 4 | Set-Content -LiteralPath (Join-Path $stagingRoot "forgone-sample-derivation.json") -Encoding UTF8

# --- Compose flow (mirrors run-job-imdb-evaluation.ps1, measure-recorded mode) ---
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
$env:JOB_IMDB_BACKGROUND_OPTIMIZER_PARAMETER_LIMIT = "30"
$env:JOB_IMDB_CAPTURE_EXPLAIN_PLANS = "true"
$env:JOB_IMDB_SKIP_TARGET_LOAD = "false"

$compose = @("compose", "-f", "docker-compose.yml", "-f", "docker-compose.job-imdb.yml")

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

function Reset-ComposeMetadataDataVolume {
    $projectName = Get-ComposeProjectName
    $volumeName = "${projectName}_metadata-db-data"
    $existing = docker volume ls --quiet --filter "name=^$volumeName$"
    if (-not [string]::IsNullOrWhiteSpace($existing)) {
        docker volume rm $volumeName | Out-Null
        if ($LASTEXITCODE -ne 0) {
            throw "docker volume rm $volumeName failed with exit code $LASTEXITCODE."
        }
    }
}

Push-Location -LiteralPath $repositoryRoot
try {
    Invoke-DockerCompose build
    Invoke-DockerCompose down --remove-orphans
    Reset-ComposeMetadataDataVolume

    Invoke-DockerCompose up -d --wait target-db metadata-db

    # Reuse a seeded IMDB target database when all 21 tables are present.
    $tableCountSql = "SELECT count(1) FROM information_schema.tables WHERE table_schema = 'public' AND table_name IN ('aka_name','aka_title','cast_info','char_name','comp_cast_type','company_name','company_type','complete_cast','info_type','keyword','kind_type','link_type','movie_companies','movie_info','movie_info_idx','movie_keyword','movie_link','name','person_info','role_type','title')"
    $dockerArgs = @($compose + @("exec", "-T", "target-db", "psql", "-U", "postgres", "-d", "tpch", "-Atc", $tableCountSql))
    $seededTables = [int]((& docker @dockerArgs | Out-String).Trim())
    if ($seededTables -eq 21) {
        Write-Host "Reusing seeded JOB/IMDB target database; skipping CSV load."
        $env:JOB_IMDB_SKIP_TARGET_LOAD = "true"
    }
    elseif ($seededTables -ne 0) {
        throw "Target database contains $seededTables of 21 JOB/IMDB tables; refusing to proceed. Re-seed via a clean JOB run first."
    }

    Invoke-DockerCompose run --rm data-loader
    Invoke-DockerCompose up -d --wait rewrite-service
    Invoke-DockerCompose run --rm --no-deps workload-runner
    Invoke-DockerCompose run --rm job-imdb-results-exporter

    $exportDirectory = Join-Path $outputRoot $runId
    New-Item -ItemType Directory -Force -Path $exportDirectory | Out-Null
    Copy-Item -LiteralPath $stagingRoot -Destination (Join-Path $exportDirectory "workload-snapshot") -Recurse -Force
    Copy-Item -LiteralPath (Join-Path $stagingRoot "forgone-sample-derivation.json") -Destination (Join-Path $exportDirectory "forgone-sample-derivation.json") -Force
    Copy-Item -LiteralPath (Join-Path $stagingRoot "recorded-candidates.json") -Destination (Join-Path $exportDirectory "recorded-candidates.json") -Force

    $runManifest = [ordered]@{
        created_at = (Get-Date).ToUniversalTime().ToString("o")
        run_id = $runId
        corpus = "job-imdb-forgone-sample"
        mode = "measure-recorded"
        source_run_id = $SourceRunId
        seed = $Seed
        sample_size = $sample.Count
        never_measured_validated_count = $neverMeasured.Count
        measurement_policy = "fixed_literal_repeated_measurement"
        pairs_per_candidate = 30
        promotion_disabled = $true
        model = $null
        workload_snapshot_path = "workload-snapshot"
    }
    $runManifest | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $exportDirectory "manifest.json") -Encoding UTF8

    & (Join-Path $PSScriptRoot "lib\analyze-results.ps1") -InputDirectory $exportDirectory -Alpha 0.05 -ImprovementThresholdPct 2.0
    if ($LASTEXITCODE -ne 0) {
        throw "Forgone-sample post-hoc analysis failed with exit code $LASTEXITCODE."
    }

    # One-paragraph distribution summary from the measured results.
    $caseResults = Import-Csv (Join-Path $exportDirectory "workload_case_results.csv")
    $measured = @()
    foreach ($caseResult in $caseResults) {
        if ($caseResult.outcome -eq "measured_recorded_candidate") {
            $measured += $caseResult
        }
    }
    $satisfying = @()
    foreach ($caseResult in $measured) {
        $details = $caseResult.details | ConvertFrom-Json
        if ($details.stage_details.evaluation.promoted -eq $true) {
            $satisfying += $caseResult
        }
    }
    $summaryText = "Forgone-improvement sample (run $runId): of $($neverMeasured.Count) validated candidates left unmeasured " +
        "by run $SourceRunId, a seeded random sample of $($measured.Count) (seed $Seed) was measured with the standard " +
        "30-pair search-phase methodology. $($satisfying.Count) of $($measured.Count) sampled candidates satisfied both the " +
        "effect (>= 2%) and test (alpha = 0.05) constraints; the remainder were neutral or negative. No candidate was " +
        "activated; this is measurement-only evidence for the false-negative-mass question (review item C12)."
    [System.IO.File]::WriteAllText((Join-Path $exportDirectory "forgone_sample_summary.md"), ("# Forgone-Improvement Sample Summary`n`n" + $summaryText + "`n"), (New-Object System.Text.UTF8Encoding $false))
    Write-Host $summaryText

    New-RawRunDataBundle `
        -RunId $runId `
        -ExportDirectory $exportDirectory `
        -Corpus "job-imdb-forgone-sample" `
        -Model "none-replay-measurement"
}
finally {
    docker @compose down --remove-orphans
    if ($LASTEXITCODE -ne 0) {
        Write-Warning "docker compose down failed with exit code $LASTEXITCODE."
    }
    Reset-ComposeMetadataDataVolume
    foreach ($name in @("JOB_IMDB_RUNNER_MODE", "JOB_IMDB_RECORDED_CANDIDATES_FILE")) {
        [System.Environment]::SetEnvironmentVariable($name, $null)
    }
    Pop-Location
}
