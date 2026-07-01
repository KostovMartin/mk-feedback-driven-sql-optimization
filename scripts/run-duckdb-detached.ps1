# SPDX-License-Identifier: GPL-3.0-or-later
#
# Launch a DuckDB evaluation run as a DETACHED host process so it survives the controlling
# session ending. The long runs orchestrate Docker (workload-runner) and then export + analyze
# into experiment-runs/. When the orchestrator runs as a child of an interactive/agent shell, that
# shell being torn down mid-run orphans the post-processing (the workload data is safe in the
# metadata-db, but export+analyze must then be re-run by hand). Running the orchestrator via
# Start-Process detaches it from this shell: it keeps going and finishes export+analyze on its own.
#
# Usage:
#   pwsh scripts/run-duckdb-detached.ps1 -Corpus job-imdb -CandidateSource mixed -Monitoring
#   pwsh scripts/run-duckdb-detached.ps1 -Corpus tpch -CandidateSource mixed
# Then watch the printed log path; the artefact lands in experiment-runs/<corpus>-evaluation/<run-id>/.

param(
    [Parameter(Mandatory = $true)]
    [ValidateSet("tpch", "real-world", "job-imdb")]
    [string] $Corpus,

    [ValidateSet("baseline", "rule", "llm", "mixed")]
    [string] $CandidateSource = "mixed",

    [string] $Model = "qwen3.6:35b-a3b-q4_K_M",

    [switch] $Monitoring,

    [int] $OllamaHostPort = 21434,

    # Any extra args forwarded verbatim to the underlying run-*-evaluation.ps1 (e.g. -SearchPairs 30).
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]] $ExtraArgs = @()
)

$ErrorActionPreference = "Stop"
$repoRoot = Split-Path -Parent $PSScriptRoot

$libScript = switch ($Corpus) {
    "tpch" { "run-tpch-evaluation.ps1" }
    "real-world" { "run-real-world-evaluation.ps1" }
    "job-imdb" { "run-job-imdb-evaluation.ps1" }
}
$scriptPath = Join-Path $repoRoot "scripts\lib\$libScript"
if (-not (Test-Path -LiteralPath $scriptPath)) { throw "Runner not found: $scriptPath" }

$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$logDir = Join-Path $repoRoot "experiment-runs\detached-logs"
New-Item -ItemType Directory -Force -Path $logDir | Out-Null
$log = Join-Path $logDir "$Corpus-duckdb-$CandidateSource-$stamp.log"
$errLog = Join-Path $logDir "$Corpus-duckdb-$CandidateSource-$stamp.err.log"

$argList = @("-NoProfile", "-File", $scriptPath, "-Engine", "duckdb", "-CandidateSource", $CandidateSource, "-Bundle")
if ($CandidateSource -in @("llm", "mixed")) { $argList += @("-Model", $Model) }
if ($Monitoring) { $argList += "-Monitoring" }
if ($ExtraArgs) { $argList += $ExtraArgs }

# DuckDB ollama coexists with other projects on a non-default host port; child inherits this.
$env:OLLAMA_HOST_PORT = "$OllamaHostPort"

$proc = Start-Process -FilePath "powershell" -ArgumentList $argList `
    -WorkingDirectory $repoRoot `
    -RedirectStandardOutput $log -RedirectStandardError $errLog `
    -WindowStyle Hidden -PassThru

Write-Host "Detached $Corpus DuckDB ($CandidateSource) run started as PID $($proc.Id)."
Write-Host "  stdout: $log"
Write-Host "  stderr: $errLog"
Write-Host "It runs independently of this shell; the artefact will appear under experiment-runs/$Corpus-evaluation/<run-id>/ and (via the runner) be analyzed automatically."
