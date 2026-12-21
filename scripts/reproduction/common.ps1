# SPDX-License-Identifier: GPL-3.0-or-later
# Shared by the optional reproduction commands. Each command selects its Compose files.
$repositoryRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..\..")).Path
$scriptLib = Join-Path $repositoryRoot "scripts\lib"
Import-Module (Join-Path $scriptLib "ExperimentRun.psm1") -Force
$profilePath = Join-Path $repositoryRoot "config\reproduction.json"
$reproduction = Get-Content -LiteralPath $profilePath -Raw | ConvertFrom-Json
if ($reproduction.version -ne 1) { throw "Unsupported reproduction profile in $profilePath." }
$promotion = $reproduction.promotion
if ($promotion.pairs -lt 1 -or $promotion.alpha -le 0 -or $promotion.alpha -ge 1 -or
    $promotion.min_improvement_pct -le 0 -or $promotion.max_candidate_cv -le 0) {
    throw "Invalid promotion thresholds in $profilePath."
}

function Get-RecordedRunId {
    param([string] $RunId, [string] $DefaultRunId)
    if ([string]::IsNullOrWhiteSpace($RunId)) { $RunId = $DefaultRunId }
    if ($RunId -notmatch '^[A-Za-z0-9][A-Za-z0-9._-]*$' -or $RunId.Contains('..')) {
        throw "Expected a source run ID without path components."
    }
    return $RunId
}

function Invoke-DockerCompose {
    param([Parameter(ValueFromRemainingArguments = $true)][string[]] $Arguments)
    $dockerArgs = @($compose + $Arguments)
    & docker @dockerArgs
    if ($LASTEXITCODE -ne 0) {
        throw "docker compose $($Arguments -join ' ') failed with exit code $LASTEXITCODE."
    }
}

function Reset-ComposeDataVolumes {
    param([switch] $MetadataOnly)
    $projectName = $env:COMPOSE_PROJECT_NAME
    if ([string]::IsNullOrWhiteSpace($projectName)) {
        $projectName = (Split-Path -Leaf $repositoryRoot).ToLowerInvariant() -replace '[^a-z0-9_-]', ''
    }
    if ($projectName -cnotmatch '^[a-z0-9][a-z0-9_-]*$') { throw "Invalid Compose project name." }
    $volumes = @("metadata-db-data")
    if (-not $MetadataOnly) { $volumes += "target-db-data" }
    foreach ($suffix in $volumes) {
        $volumeName = "${projectName}_$suffix"
        $existing = docker volume ls --quiet --filter "name=^$volumeName$"
        if ($LASTEXITCODE -ne 0) { throw "Could not list Docker volumes." }
        if ($existing -ceq $volumeName) {
            docker volume rm $volumeName | Out-Null
            if ($LASTEXITCODE -ne 0) { throw "Failed to reset $volumeName." }
        }
    }
}

function Initialize-RecordedJob {
    param([string] $RunId, [string] $OutputRoot, [string] $StagingRoot)
    $env:JOB_IMDB_RESULT_RUN_ID = $RunId
    $env:JOB_IMDB_RESULTS_HOST_PATH = $OutputRoot
    $env:JOB_IMDB_WORKLOAD_HOST_PATH = $StagingRoot
    $env:JOB_IMDB_WORKLOAD_MANIFEST_FILE = "/app/job-imdb/recorded-candidates.json"
    $env:JOB_IMDB_RUNNER_MODE = "measure-recorded"
    $env:JOB_IMDB_RECORDED_CANDIDATES_FILE = $env:JOB_IMDB_WORKLOAD_MANIFEST_FILE
    $env:JOB_IMDB_ENABLE_RULES = "false"
    $env:JOB_IMDB_ENABLE_LLM = "false"
    $env:JOB_IMDB_MAX_LLM_CANDIDATES = "0"
    $env:JOB_IMDB_RUN_HELD_OUT_EVALUATION = "false"
    $env:JOB_IMDB_OPTIMIZER_PROFILE = "job-imdb"
    $env:JOB_IMDB_MIN_PROMOTION_PAIRS = [string]$promotion.pairs
    $env:JOB_IMDB_BACKGROUND_OPTIMIZER_PARAMETER_LIMIT = [string]$promotion.pairs
    $env:JOB_IMDB_PROMOTION_ALPHA = [string]$promotion.alpha
    $env:JOB_IMDB_PROMOTION_MIN_IMPROVEMENT_PCT = [string]$promotion.min_improvement_pct
    $env:JOB_IMDB_PROMOTION_MAX_CANDIDATE_CV = [string]$promotion.max_candidate_cv
    $env:JOB_IMDB_CAPTURE_EXPLAIN_PLANS = "true"
    $env:JOB_IMDB_SKIP_TARGET_LOAD = "false"
}

function Test-JobTargetSeeded {
    $tables = @(
        "aka_name", "aka_title", "cast_info", "char_name", "comp_cast_type", "company_name",
        "company_type", "complete_cast", "info_type", "keyword", "kind_type", "link_type",
        "movie_companies", "movie_info", "movie_info_idx", "movie_keyword", "movie_link",
        "name", "person_info", "role_type", "title"
    )
    $sql = "SELECT count(1) FROM information_schema.tables WHERE table_schema = 'public' AND table_name IN ('$($tables -join "','")')"
    $count = (Invoke-DockerCompose exec -T target-db psql -U postgres -d tpch -Atc $sql | Out-String).Trim()
    if ($count -eq "0") { return $false }
    if ($count -ne [string]$tables.Count) {
        throw "Target database contains $count of $($tables.Count) JOB/IMDB tables. Re-seed via a clean JOB run first."
    }
    Write-Host "Reusing seeded JOB/IMDB target database. Skipping CSV load."
    return $true
}

# Both JOB replays consume the same export. ZIPs can omit the loose query files,
# so use the recorded template text for the same fingerprint when needed.
function New-RecordedJobWorkload {
    param(
        [string] $SourceRun,
        [string] $StagingRoot,
        [string] $LabelPrefix,
        [object[]] $Candidates
    )
    if (-not $Candidates.Count) { throw "No matching candidates in $SourceRun." }
    $snapshot = Join-Path $SourceRun "workload-snapshot"
    $invocations = @{}
    foreach ($row in Import-Csv -LiteralPath (Join-Path $SourceRun "invocations.csv")) {
        $invocations[$row.id] = $row.generation_parameters | ConvertFrom-Json
    }
    $templates = @{}
    $templatePath = Join-Path $SourceRun "query_templates.csv"
    if (Test-Path -LiteralPath $templatePath) {
        foreach ($row in Import-Csv -LiteralPath $templatePath) {
            $templates[$row.template_fingerprint] = $row.normalized_sql
        }
    }

    $queries = Join-Path $StagingRoot "queries"
    $parameters = Join-Path $StagingRoot "parameters"
    New-Item -ItemType Directory -Force -Path $queries, $parameters | Out-Null
    $entries = @(foreach ($candidate in $Candidates) {
        $generation = $invocations[$candidate.invocation_id]
        if ($null -eq $generation) { throw "No invocation metadata for candidate $($candidate.id)." }
        $queryFile = $generation.query_file
        $parameterFile = $generation.search_parameter_file
        if ($queryFile -notmatch '^[A-Za-z0-9_-]+\.sql$' -or $parameterFile -notmatch '^[A-Za-z0-9_-]+\.json$') {
            throw "Unexpected JOB query or parameter filename for candidate $($candidate.id)."
        }
        $source = Join-Path $snapshot "queries\$queryFile"
        $target = Join-Path $queries $queryFile
        if (Test-Path -LiteralPath $source -PathType Leaf) {
            Copy-Item -LiteralPath $source -Destination $target -Force
        }
        else {
            $sql = $templates[$candidate.template_fingerprint]
            if ([string]::IsNullOrWhiteSpace($sql)) { throw "Missing query text for $queryFile." }
            [System.IO.File]::WriteAllText($target, $sql, [System.Text.UTF8Encoding]::new($false))
        }
        Copy-Item -LiteralPath (Join-Path $snapshot "parameters\$parameterFile") -Destination $parameters -Force
        [ordered]@{
            workload_label = "$($LabelPrefix)_$($generation.workload_label)_$($candidate.id.Substring(0, 8))"
            query_file = $queryFile
            parameter_file = $parameterFile
            candidate_sql = $candidate.sql_text
            source_type = $candidate.source_type
            source_detail = $candidate.source_detail
            provenance_run_id = Split-Path -Leaf $SourceRun
            provenance_candidate_id = $candidate.id
        }
    })
    ConvertTo-Json -InputObject $entries -Depth 4 | Set-Content -LiteralPath (Join-Path $StagingRoot "recorded-candidates.json") -Encoding UTF8
}
