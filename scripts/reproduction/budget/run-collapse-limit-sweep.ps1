# SPDX-License-Identifier: GPL-3.0-or-later
# B2 (review item R5+): re-measure the explicit-join confirmations under a raised
# join_collapse_limit / from_collapse_limit to test whether the wins are a collapse-limit
# artifact. Measure-recorded mode (no generation, no activation): each recorded explicit-join
# confirmed candidate is re-measured vs its baseline with the target-db collapse limits set to
# -CollapseLimit. Run at 8 (control) and 12/16 (treatment) and compare. New run IDs; nothing
# existing is modified.
param(
    [string] $SourceRunId,
    [int] $CollapseLimit = 12
)

$ErrorActionPreference = "Stop"
. (Join-Path $PSScriptRoot "..\common.ps1")

$SourceRunId = Get-RecordedRunId $SourceRunId $reproduction.runs.job_imdb_mixed
$sourceRun = Join-Path $repositoryRoot "experiment-runs\job-imdb-evaluation\$SourceRunId"
$snapshotRoot = Join-Path $sourceRun "workload-snapshot"
foreach ($required in @($sourceRun, $snapshotRoot)) {
    if (-not (Test-Path -LiteralPath $required)) { throw "Required source path not found: $required" }
}

$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$runId = "job-imdb-collapse$CollapseLimit-$stamp"

# --- Select the explicit-join confirmations (promoted rule:implicit_to_explicit_join) ---
$candidates = Import-Csv (Join-Path $sourceRun "candidates.csv")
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
New-RecordedJobWorkload -SourceRun $sourceRun -StagingRoot $stagingRoot -LabelPrefix "collapse$CollapseLimit" -Candidates $selected
$sampledIds = @($selected | ForEach-Object { $_.id })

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
$overridePath = Join-Path $stagingRoot "docker-compose.collapse-override.yml"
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

Initialize-RecordedJob -RunId $runId -OutputRoot $outputRoot -StagingRoot $stagingRoot

$compose = @("compose", "-f", "docker-compose.yml", "-f", "docker-compose.job-imdb.yml", "-f", $overridePath)

Push-Location -LiteralPath $repositoryRoot
try {
    Invoke-DockerCompose build
    Invoke-DockerCompose down --remove-orphans
    Reset-ComposeDataVolumes -MetadataOnly
    Invoke-DockerCompose up -d --wait target-db metadata-db

    # confirm the collapse limit is actually in force
    $gucArgs = @($compose + @("exec", "-T", "target-db", "psql", "-U", "postgres", "-d", "tpch", "-Atc", "SHOW join_collapse_limit"))
    $activeLimit = ((& docker @gucArgs | Out-String).Trim())
    Write-Host "target-db join_collapse_limit in force: $activeLimit (expected $CollapseLimit)."
    if ($activeLimit -ne [string]$CollapseLimit) { throw "Collapse limit override not in force ($activeLimit != $CollapseLimit)." }

    if (Test-JobTargetSeeded) { $env:JOB_IMDB_SKIP_TARGET_LOAD = "true" }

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
        pairs_per_candidate = $promotion.pairs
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
    $lines += "At join_collapse_limit = $CollapseLimit, $remained of $measured explicit-join candidates still satisfy the effect (>= $($promotion.min_improvement_pct)%) + test constraints."
    [System.IO.File]::WriteAllText((Join-Path $exportDirectory "collapse_sweep_summary.md"), (($lines -join "`n") + "`n"), (New-Object System.Text.UTF8Encoding $false))
    Write-Host "At limit $CollapseLimit, $remained of $measured explicit-join candidates remain confirmed (effect+test)."

    New-RawRunDataBundle -RunId $runId -ExportDirectory $exportDirectory -Corpus "job-imdb-collapse-sweep" -Model "none-replay-measurement"
}
finally {
    docker @compose down --remove-orphans | Out-Null
    Reset-ComposeDataVolumes -MetadataOnly
    foreach ($name in @("JOB_IMDB_RUNNER_MODE", "JOB_IMDB_RECORDED_CANDIDATES_FILE")) { [System.Environment]::SetEnvironmentVariable($name, $null) }
    Pop-Location
}
