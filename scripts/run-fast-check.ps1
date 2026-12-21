$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot

function Invoke-Native {
    param(
        [Parameter(Mandatory = $true)]
        [string] $Command,

        [Parameter(ValueFromRemainingArguments = $true)]
        [string[]] $Arguments
    )

    $displayCommand = (@($Command) + $Arguments) -join " "
    Write-Host ">> $displayCommand"
    & $Command @Arguments

    if ($LASTEXITCODE -ne 0) {
        throw "Command failed with exit code ${LASTEXITCODE}: $displayCommand"
    }
}

Push-Location -LiteralPath $RepoRoot
try {
    # Parse every helper and optional reproduction command without executing any of them.
    $scripts = Get-ChildItem -LiteralPath $PSScriptRoot -File -Recurse |
        Where-Object { $_.Extension -in @(".ps1", ".psm1") }
    foreach ($script in $scripts) {
        $errors = $null
        $null = [System.Management.Automation.Language.Parser]::ParseFile(
            $script.FullName, [ref]$null, [ref]$errors
        )
        if ($errors) { throw "Syntax error in $($script.FullName): $($errors -join ' ')" }
    }
    Write-Host "Parsed $($scripts.Count) PowerShell files."
    $pythonFiles = @(Get-ChildItem -LiteralPath "tpch-generator", "scripts\reproduction" -File -Recurse -Filter "*.py" |
        Select-Object -ExpandProperty FullName)
    Invoke-Native python -m py_compile @pythonFiles

    # A pip install can provide the uv module without adding its launcher to PATH.
    $uv = if (Get-Command uv -CommandType Application -ErrorAction SilentlyContinue) {
        @("uv")
    } else {
        @("python", "-m", "uv")
    }
    $uv += @("--directory", "src\rewrite-service", "run", "--locked")
    Invoke-Native @uv ruff check app tests
    Invoke-Native @uv mypy app
    # Keep temporary test fixtures inside the ignored workspace on shared Windows hosts.
    $previousTempRoot = $env:PYTEST_DEBUG_TEMPROOT
    try {
        if (-not $previousTempRoot) {
            $testOutput = Join-Path $RepoRoot ".test-output"
            $env:PYTEST_DEBUG_TEMPROOT = (New-Item -ItemType Directory -Force -Path $testOutput).FullName
        }
        Invoke-Native @uv pytest
    } finally {
        $env:PYTEST_DEBUG_TEMPROOT = $previousTempRoot
    }

    $runner = "src\QueryOptimizer.WorkloadRunner\QueryOptimizer.WorkloadRunner.csproj"
    $tests = "tests\QueryOptimizer.WorkloadRunner.Tests\QueryOptimizer.WorkloadRunner.Tests.csproj"
    Invoke-Native dotnet restore $runner
    Invoke-Native dotnet build $runner --no-restore
    Invoke-Native dotnet restore $tests
    Invoke-Native dotnet run --project $tests --no-restore
    Write-Host "Fast check completed."
} finally {
    Pop-Location
}
