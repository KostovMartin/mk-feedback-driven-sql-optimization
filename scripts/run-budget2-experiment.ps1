# SPDX-License-Identifier: GPL-3.0-or-later
param(
    [Parameter(Mandatory = $true)]
    [string] $Model,
    [string] $SourceRunId = "job-imdb-mixed-20260523-101959",
    [int] $Budget = 2
)

$ErrorActionPreference = "Stop"

Import-Module (Join-Path $PSScriptRoot "lib\ExperimentRun.psm1") -Force

$repositoryRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..")).Path
$sourceRun = Join-Path $repositoryRoot "experiment-runs\job-imdb-evaluation\$SourceRunId"
if (-not (Test-Path -LiteralPath $sourceRun)) {
    throw "Source run export not found: $sourceRun"
}

$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$runId = "job-imdb-budget$Budget-$stamp"

# --- Subset derivation (recorded; resolves the 13-vs-57 overlap discrepancy) ---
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

$previousBudget = $env:JOB_IMDB_MEASUREMENT_BUDGET_PER_TEMPLATE
$env:JOB_IMDB_MEASUREMENT_BUDGET_PER_TEMPLATE = [string]$Budget

Push-Location -LiteralPath $repositoryRoot
try {
    # The budget-2 evidence is the argmax selection over measured candidates; it does not
    # need resource/energy monitoring. The GPU-monitoring profile (dcgm-exporter) attached to
    # `docker compose run` is the one configuration difference behind a post-runner hang
    # observed on 2026-06-12 (the runner completed all templates and wrote them to the
    # metadata DB, but the parent process blocked before the export step). The drift run
    # (-Monitoring, no GPU) and the forgone run (no monitoring) both complete cleanly, so the
    # auxiliary monitoring stack is omitted here for reliability.
    & (Join-Path $PSScriptRoot "lib\run-job-imdb-evaluation.ps1") `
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
    if ($null -eq $previousBudget) {
        [System.Environment]::SetEnvironmentVariable("JOB_IMDB_MEASUREMENT_BUDGET_PER_TEMPLATE", $null)
    }
    else {
        $env:JOB_IMDB_MEASUREMENT_BUDGET_PER_TEMPLATE = $previousBudget
    }
    Pop-Location
}
