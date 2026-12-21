# SPDX-License-Identifier: GPL-3.0-or-later
param(
    [string] $SourceRunId,
    [int] $Seed = 424242,
    [int] $SampleSize = 20
)

$ErrorActionPreference = "Stop"

. (Join-Path $PSScriptRoot "..\common.ps1")

$SourceRunId = Get-RecordedRunId $SourceRunId $reproduction.runs.job_imdb_mixed
$sourceRun = Join-Path $repositoryRoot "experiment-runs\job-imdb-evaluation\$SourceRunId"
$snapshotRoot = Join-Path $sourceRun "workload-snapshot"
foreach ($required in @($sourceRun, $snapshotRoot)) {
    if (-not (Test-Path -LiteralPath $required)) {
        throw "Required source path not found: $required"
    }
}

$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$runId = "job-imdb-forgone-$stamp"

# Derive the never-measured validated set.
$candidates = Import-Csv (Join-Path $sourceRun "candidates.csv")
$neverMeasured = @()
foreach ($candidate in $candidates) {
    if ($candidate.semantic_status -eq "validated" -and [int]$candidate.benchmark_runs -eq 0) {
        $neverMeasured += $candidate
    }
}
$neverMeasured = @($neverMeasured | Sort-Object id)
Write-Host "Never-measured validated candidates in ${SourceRunId}: $($neverMeasured.Count)."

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
New-RecordedJobWorkload -SourceRun $sourceRun -StagingRoot $stagingRoot -LabelPrefix "forgone" -Candidates $sample
$sampledIds = @($sample | ForEach-Object { $_.id })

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

Initialize-RecordedJob -RunId $runId -OutputRoot $outputRoot -StagingRoot $stagingRoot

$compose = @("compose", "-f", "docker-compose.yml", "-f", "docker-compose.job-imdb.yml")

Push-Location -LiteralPath $repositoryRoot
try {
    Invoke-DockerCompose build
    Invoke-DockerCompose down --remove-orphans
    Reset-ComposeDataVolumes -MetadataOnly

    Invoke-DockerCompose up -d --wait target-db metadata-db

    # Reuse a seeded IMDB target database when all 21 tables are present.
    if (Test-JobTargetSeeded) { $env:JOB_IMDB_SKIP_TARGET_LOAD = "true" }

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
        pairs_per_candidate = $promotion.pairs
        promotion_disabled = $true
        model = $null
        workload_snapshot_path = "workload-snapshot"
    }
    $runManifest | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $exportDirectory "manifest.json") -Encoding UTF8

    & (Join-Path $scriptLib "analyze-results.ps1") -InputDirectory $exportDirectory -Alpha $promotion.alpha -ImprovementThresholdPct $promotion.min_improvement_pct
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
        "$($promotion.pairs)-pair search-phase methodology. $($satisfying.Count) of $($measured.Count) sampled candidates satisfied both the " +
        "effect (>= $($promotion.min_improvement_pct)%) and test (alpha = $($promotion.alpha)) constraints; the remainder were neutral or negative. No candidate was " +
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
    Reset-ComposeDataVolumes -MetadataOnly
    foreach ($name in @("JOB_IMDB_RUNNER_MODE", "JOB_IMDB_RECORDED_CANDIDATES_FILE")) {
        [System.Environment]::SetEnvironmentVariable($name, $null)
    }
    Pop-Location
}
