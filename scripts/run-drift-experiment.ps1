# SPDX-License-Identifier: GPL-3.0-or-later
param(
    [ValidateSet("c", "e", "m")]
    [string] $DriftScenario = "m",
    [string] $ScaleFactor = "1",
    [int] $Tau = 10,
    [double] $K = 1.0,
    [double] $H = 4.0,
    [int] $BatchPairs = 30,
    [int] $DriftAfterBatch = 3,
    [int] $HorizonBatches = 10,
    [int] $BenchmarkIterations = 9,
    [switch] $PilotMode
)

$ErrorActionPreference = "Stop"

Import-Module (Join-Path $PSScriptRoot "lib\ExperimentRun.psm1") -Force

$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$prefix = if ($PilotMode) { "drift-pilot" } else { "drift-rules" }
$runId = "$prefix-$DriftScenario-$stamp"
$repositoryRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..")).Path

Push-Location -LiteralPath $repositoryRoot
try {
    & (Join-Path $PSScriptRoot "lib\run-drift-evaluation.ps1") `
        -DriftScenario $DriftScenario `
        -ScaleFactor $ScaleFactor `
        -RunId $runId `
        -Tau $Tau -K $K -H $H -BatchPairs $BatchPairs `
        -DriftAfterBatch $DriftAfterBatch -HorizonBatches $HorizonBatches `
        -BenchmarkIterations $BenchmarkIterations `
        -Monitoring:(-not $PilotMode) -GpuMonitoring:$false `
        -PilotMode:$PilotMode

    if (-not $PilotMode) {
        New-RawRunDataBundle `
            -RunId $runId `
            -ExportDirectory (Join-Path $repositoryRoot "experiment-runs\drift-evaluation\$runId") `
            -Corpus "real-world-drift" `
            -Model "none-rules-only"
    }
}
finally {
    Pop-Location
}
