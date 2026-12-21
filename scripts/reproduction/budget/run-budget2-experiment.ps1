# SPDX-License-Identifier: GPL-3.0-or-later
param(
    [Parameter(Mandatory = $true)]
    [string] $Model,
    [string] $SourceRunId,
    [int] $Budget = 2
)

$ErrorActionPreference = "Stop"

. (Join-Path $PSScriptRoot "..\common.ps1")

$SourceRunId = Get-RecordedRunId $SourceRunId $reproduction.runs.job_imdb_mixed
$sourceRun = Join-Path $repositoryRoot "experiment-runs\job-imdb-evaluation\$SourceRunId"
if (-not (Test-Path -LiteralPath $sourceRun)) {
    throw "Source run export not found: $sourceRun"
}

$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$runId = "job-imdb-budget$Budget-$stamp"

# Derive the subset from measured templates with both rule and model proposals.
$candidates = Import-Csv (Join-Path $sourceRun "candidates.csv")
$caseResults = Import-Csv (Join-Path $sourceRun "workload_case_results.csv")

$validated = @()
foreach ($candidate in $candidates) {
    if ($candidate.semantic_status -eq "validated") {
        $validated += $candidate
    }
}

$validatedOverlapTemplates = @()
foreach ($group in ($validated | Group-Object template_fingerprint)) {
    $ruleCount = 0
    $llmCount = 0
    foreach ($candidate in $group.Group) {
        if ($candidate.source_type -eq "rule") { $ruleCount++ }
        if ($candidate.source_type -eq "llm") { $llmCount++ }
    }
    if ($ruleCount -ge 1 -and $llmCount -ge 1) {
        $validatedOverlapTemplates += $group.Name
    }
}

$measuredOverlap = @()
foreach ($caseResult in $caseResults) {
    if ([int]$caseResult.benchmark_pairs -gt 0 -and $validatedOverlapTemplates -contains $caseResult.template_fingerprint) {
        $measuredOverlap += $caseResult
    }
}
$queryIds = @($measuredOverlap | ForEach-Object { [System.IO.Path]::GetFileNameWithoutExtension($_.query_file) } | Sort-Object -Unique)

if ($queryIds.Count -eq 0) {
    throw "Subset derivation produced no query ids; inspect the source run export."
}

$derivation = [ordered]@{
    source_run_id = $SourceRunId
    criterion = "templates with >=1 validated rule candidate AND >=1 validated llm candidate in the source run, restricted to cases whose measurement slot was exercised (benchmark_pairs > 0)"
    validated_overlap_template_count = $validatedOverlapTemplates.Count
    measured_overlap_case_count = $measuredOverlap.Count
    query_ids = $queryIds
    budget = $Budget
    derived_at = (Get-Date).ToUniversalTime().ToString("o")
}
Write-Host "Budget-$Budget subset: $($queryIds.Count) cases ($($queryIds -join ', ')); validated-overlap templates in source run: $($validatedOverlapTemplates.Count)."

$settings = @{
    JOB_IMDB_MEASUREMENT_BUDGET_PER_TEMPLATE = $Budget
    JOB_IMDB_MIN_PROMOTION_PAIRS = $promotion.pairs
    JOB_IMDB_PROMOTION_ALPHA = $promotion.alpha
    JOB_IMDB_PROMOTION_MIN_IMPROVEMENT_PCT = $promotion.min_improvement_pct
    JOB_IMDB_PROMOTION_MAX_CANDIDATE_CV = $promotion.max_candidate_cv
}
$previous = @{}

Push-Location -LiteralPath $repositoryRoot
try {
    foreach ($name in $settings.Keys) {
        $previous[$name] = [Environment]::GetEnvironmentVariable($name)
        [Environment]::SetEnvironmentVariable($name, [string]$settings[$name])
    }
    # Only the measured candidates enter the budget comparison. Monitoring is disabled.
    & (Join-Path $scriptLib "run-job-imdb-evaluation.ps1") `
        -CandidateSource mixed `
        -Model $Model `
        -RunId $runId `
        -QueryIds $queryIds

    $exportDirectory = Join-Path $repositoryRoot "experiment-runs\job-imdb-evaluation\$runId"
    $derivation | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $exportDirectory "budget2-subset-derivation.json") -Encoding UTF8

    New-RawRunDataBundle `
        -RunId $runId `
        -ExportDirectory $exportDirectory `
        -Corpus "job-imdb-budget$Budget" `
        -Model $Model
}
finally {
    foreach ($name in $previous.Keys) {
        [Environment]::SetEnvironmentVariable($name, $previous[$name])
    }
    Pop-Location
}
