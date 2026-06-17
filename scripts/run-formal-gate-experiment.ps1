# SPDX-License-Identifier: GPL-3.0-or-later
param(
    [string] $SourceRunId = "real-world-sf1-mixed-20260524-214617",
    [int] $InstanceBudget = 12,
    [int] $Seed = 7
)

$ErrorActionPreference = "Stop"

Import-Module (Join-Path $PSScriptRoot "lib\ExperimentRun.psm1") -Force

$repositoryRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..")).Path
$sourceRun = Join-Path $repositoryRoot "experiment-runs\real-world-evaluation\$SourceRunId"
$candidatesCsv = Join-Path $sourceRun "candidates.csv"
$invocationsCsv = Join-Path $sourceRun "invocations.csv"
foreach ($required in @($sourceRun, $candidatesCsv, $invocationsCsv)) {
    if (-not (Test-Path -LiteralPath $required)) {
        throw "Required source path not found: $required"
    }
}

$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$runId = "real-world-formal-gate-$stamp"

# --- Derive the validated candidate set from the source run export ---
$candidates = Import-Csv $candidatesCsv
$invocations = Import-Csv $invocationsCsv
$invocationLookup = @{}
foreach ($invocation in $invocations) {
    $generation = $invocation.generation_parameters | ConvertFrom-Json
    $invocationLookup[$invocation.id] = $generation
}

$validated = @()
foreach ($candidate in $candidates) {
    if ($candidate.semantic_status -eq "validated") {
        $validated += $candidate
    }
}
$validated = @($validated | Sort-Object id)
Write-Host "Validated candidates in ${SourceRunId}: $($validated.Count) (replayed through the PostgreSQL adversarial equivalence gate)."

# --- Stage the recorded-candidates sidecar into the real-world workload tree ---
# The real-world corpus is mounted from benchmark-data\tpch\sf1\real-world to /app/tpch/real-world
# (see docker-compose.tpch.yml workload-runner volume), so the sidecar lives alongside it.
$scaleFactor = "1"
$realWorldRoot = Join-Path $repositoryRoot "benchmark-data\tpch\sf$scaleFactor\real-world"
if (-not (Test-Path -LiteralPath $realWorldRoot)) {
    throw "Real-world workload root not found: $realWorldRoot. Seed the real-world corpus before running the formal gate."
}

$sidecarName = "recorded-candidates-$runId.json"
$sidecarPath = Join-Path $realWorldRoot $sidecarName

$entries = @()
$sampledIds = @()
foreach ($candidate in $validated) {
    $generation = $invocationLookup[$candidate.invocation_id]
    if ($null -eq $generation) {
        throw "No invocation metadata for candidate $($candidate.id)."
    }
    $queryFile = $generation.query_file
    $parameterFile = $generation.search_parameter_file
    $sampledIds += $candidate.id
    $entries += [ordered]@{
        workload_label = "formal_gate_$($generation.workload_label)_$($candidate.id.Substring(0, 8))"
        query_file = $queryFile
        parameter_file = $parameterFile
        candidate_sql = $candidate.sql_text
        source_type = $candidate.source_type
        source_detail = $candidate.source_detail
        provenance_run_id = $SourceRunId
        provenance_candidate_id = $candidate.id
    }
}
ConvertTo-Json -InputObject $entries -Depth 4 | Set-Content -LiteralPath $sidecarPath -Encoding UTF8

$derivation = [ordered]@{
    source_run_id = $SourceRunId
    criterion = "semantic_status = validated in the source run export"
    validated_count = $validated.Count
    instance_budget = $InstanceBudget
    seed = $Seed
    sidecar_file = $sidecarName
    sampled_candidate_ids = $sampledIds
    derived_at = (Get-Date).ToUniversalTime().ToString("o")
}
ConvertTo-Json -InputObject $derivation -Depth 4 | Set-Content -LiteralPath (Join-Path $realWorldRoot "formal-gate-derivation-$runId.json") -Encoding UTF8

# --- Compose flow (mirrors run-real-world-evaluation.ps1, gate-recorded mode) ---
if ([string]::IsNullOrWhiteSpace($env:DOCKER_CONFIG)) {
    $localDockerConfig = Join-Path $repositoryRoot ".docker"
    New-Item -ItemType Directory -Force -Path $localDockerConfig | Out-Null
    $env:DOCKER_CONFIG = $localDockerConfig
}

$outputRoot = Join-Path $repositoryRoot "experiment-runs\real-world-evaluation"
New-Item -ItemType Directory -Force -Path $outputRoot | Out-Null

$env:TPCH_SCALE_FACTOR = $scaleFactor
$env:TPCH_RESULT_RUN_ID = $runId
$env:TPCH_RESULTS_HOST_PATH = $outputRoot
$env:TPCH_QUERIES_PATH = "/app/tpch/real-world/queries"
$env:TPCH_PARAMETERS_PATH = "/app/tpch/real-world/parameters"
$env:TPCH_WORKLOAD_MANIFEST_FILE = "/app/tpch/real-world/$sidecarName"
$env:TPCH_OPTIMIZER_PROFILE = "real-world-tpch"
$env:TPCH_RUNNER_MODE = "gate-recorded"
$env:TPCH_RECORDED_CANDIDATES_FILE = "/app/tpch/real-world/$sidecarName"
$env:TPCH_ADVERSARIAL_GATE_ENABLED = "true"
$env:TPCH_ADVERSARIAL_GATE_INSTANCE_BUDGET = [string]$InstanceBudget
$env:TPCH_ADVERSARIAL_GATE_SEED = [string]$Seed
$env:TPCH_ENABLE_RULES = "false"
$env:TPCH_ENABLE_LLM = "false"
$env:TPCH_MAX_LLM_CANDIDATES = "0"
$env:TPCH_RUN_HELD_OUT_EVALUATION = "false"
$env:TPCH_CAPTURE_EXPLAIN_PLANS = "false"

# Salvage note: the runner writes formal_equivalence_checks incrementally, one row per gated
# candidate. If the runner hangs after the gate loop completes, re-run the exporter
# (tpch-results-exporter) on its own to recover the rows already persisted to the metadata DB.

$compose = @("compose", "-f", "docker-compose.yml", "-f", "docker-compose.tpch.yml")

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

function Remove-DockerVolumeIfExists {
    param([string] $Name)
    $existing = docker volume ls --quiet --filter "name=^$Name$"
    if (-not [string]::IsNullOrWhiteSpace($existing)) {
        docker volume rm $Name | Out-Null
        if ($LASTEXITCODE -ne 0) {
            throw "docker volume rm $Name failed with exit code $LASTEXITCODE."
        }
    }
}

function Reset-ComposeDataVolumes {
    $projectName = Get-ComposeProjectName
    Remove-DockerVolumeIfExists -Name "${projectName}_target-db-data"
    Remove-DockerVolumeIfExists -Name "${projectName}_metadata-db-data"
}

Push-Location -LiteralPath $repositoryRoot
try {
    Invoke-DockerCompose build
    Invoke-DockerCompose down --remove-orphans
    Reset-ComposeDataVolumes

    Invoke-DockerCompose up -d --wait target-db metadata-db
    Invoke-DockerCompose run --rm data-loader
    Invoke-DockerCompose up -d --wait rewrite-service
    Invoke-DockerCompose run --rm --no-deps workload-runner

    # Exporter is re-runnable: see salvage note above.
    Invoke-DockerCompose run --rm tpch-results-exporter

    $exportDirectory = Join-Path $outputRoot $runId
    New-Item -ItemType Directory -Force -Path $exportDirectory | Out-Null
    Copy-Item -LiteralPath $sidecarPath -Destination (Join-Path $exportDirectory "recorded-candidates.json") -Force
    Copy-Item -LiteralPath (Join-Path $realWorldRoot "formal-gate-derivation-$runId.json") -Destination (Join-Path $exportDirectory "formal-gate-derivation.json") -Force

    $runManifest = [ordered]@{
        created_at = (Get-Date).ToUniversalTime().ToString("o")
        run_id = $runId
        corpus = "custom-real-world-suboptimal-tpch"
        mode = "gate-recorded"
        source_run_id = $SourceRunId
        validated_count = $validated.Count
        adversarial_gate_enabled = $true
        adversarial_gate_instance_budget = $InstanceBudget
        adversarial_gate_seed = $Seed
        promotion_disabled = $true
        benchmarking_disabled = $true
        model = $null
        recorded_candidates_file = $sidecarName
    }
    $runManifest | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $exportDirectory "manifest.json") -Encoding UTF8

    & (Join-Path $PSScriptRoot "lib\analyze-results.ps1") -InputDirectory $exportDirectory -Alpha 0.05 -ImprovementThresholdPct 2.0
    if ($LASTEXITCODE -ne 0) {
        throw "Formal-gate post-hoc analysis failed with exit code $LASTEXITCODE."
    }

    # One-paragraph summary from the persisted formal_equivalence_checks export.
    $formalChecksCsv = Join-Path $exportDirectory "formal_equivalence_checks.csv"
    $gated = @()
    $supported = @()
    $empiricalEq = @()
    $provenNeq = @()
    $unsupported = @()
    $errored = @()
    if (Test-Path -LiteralPath $formalChecksCsv) {
        $gated = @(Import-Csv $formalChecksCsv)
        foreach ($row in $gated) {
            if ($row.supported_fragment -eq "t" -or $row.supported_fragment -eq "true") {
                $supported += $row
            }
            switch ($row.status) {
                "EMPIRICAL_EQ" { $empiricalEq += $row }
                "PROVEN_NEQ" { $provenNeq += $row }
                "UNSUPPORTED_FRAGMENT" { $unsupported += $row }
                "ERROR" { $errored += $row }
            }
        }
    }
    $errorClause = if ($errored.Count -gt 0) { " and $($errored.Count) returned ERROR" } else { "" }
    $candidateNoun = if ($validated.Count -eq 1) { "validated candidate" } else { "validated candidates" }
    $replayVerb = if ($gated.Count -eq 1) { "was" } else { "were" }
    $neqVerb = if ($provenNeq.Count -eq 1) { "was" } else { "were" }
    $summaryText = "Formal-gate experiment (run $runId): of $($validated.Count) $candidateNoun from run " +
        "$SourceRunId, $($gated.Count) $replayVerb replayed through the PostgreSQL adversarial equivalence gate " +
        "(instance budget $InstanceBudget, seed $Seed). $($supported.Count) fell inside the supported fragment. " +
        "Of those, $($empiricalEq.Count) survived every adversarial instance (EMPIRICAL_EQ; empirically equivalent, " +
        "not a proof of equivalence) and $($provenNeq.Count) $neqVerb refuted by a concrete counterexample (PROVEN_NEQ). " +
        "$($unsupported.Count) fell outside the supported fragment (UNSUPPORTED_FRAGMENT)$errorClause. " +
        "The gate is sound for non-equivalence only and never asserts PROVEN_EQ. This run performs no benchmarking " +
        "and activates no candidate; it is formal-equivalence evidence only. Every candidate had already passed " +
        "full row comparison on real data in the provenance run, so each PROVEN_NEQ is a non-equivalent rewrite that " +
        "the empirical check missed."
    [System.IO.File]::WriteAllText((Join-Path $exportDirectory "formal_gate_summary.md"), ("# Formal Gate Experiment Summary`n`n" + $summaryText + "`n"), (New-Object System.Text.UTF8Encoding $false))
    Write-Host $summaryText

    New-RawRunDataBundle `
        -RunId $runId `
        -ExportDirectory $exportDirectory `
        -Corpus "real-world-formal-gate" `
        -Model "none-formal-gate-replay"
}
finally {
    docker @compose down --remove-orphans
    if ($LASTEXITCODE -ne 0) {
        Write-Warning "docker compose down failed with exit code $LASTEXITCODE."
    }
    Reset-ComposeDataVolumes
    foreach ($name in @("TPCH_RUNNER_MODE", "TPCH_RECORDED_CANDIDATES_FILE", "TPCH_ADVERSARIAL_GATE_ENABLED")) {
        [System.Environment]::SetEnvironmentVariable($name, $null)
    }
    Pop-Location
}
