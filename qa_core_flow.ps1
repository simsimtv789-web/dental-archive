param(
    [switch]$SkipInstall,
    [string]$PythonPath = ""
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

function Resolve-PythonRunner {
    if (-not [string]::IsNullOrWhiteSpace($PythonPath)) {
        if (-not (Test-Path -LiteralPath $PythonPath)) {
            throw "Specified Python path was not found: $PythonPath"
        }

        return @{
            Path = (Resolve-Path -LiteralPath $PythonPath).Path
            UseLauncher = $false
        }
    }

    $python = Get-Command python -ErrorAction SilentlyContinue
    if ($python) {
        return @{
            Path = $python.Source
            UseLauncher = $false
        }
    }

    $py = Get-Command py -ErrorAction SilentlyContinue
    if ($py) {
        return @{
            Path = $py.Source
            UseLauncher = $true
        }
    }

    throw "Python was not found. Install Python or add it to PATH, then run this QA script again."
}

function Invoke-ProjectPython {
    param(
        [Parameter(Mandatory = $true)]
        [hashtable]$Runner,
        [Parameter(Mandatory = $true)]
        [string[]]$Arguments
    )

    if ($Runner.UseLauncher) {
        & $Runner.Path -3 @Arguments
    }
    else {
        & $Runner.Path @Arguments
    }
}

$runner = Resolve-PythonRunner
Write-Host "Using Python: $($runner.Path)"

if (-not $SkipInstall) {
    Write-Host "Checking required packages..."
    Invoke-ProjectPython -Runner $runner -Arguments @("-m", "pip", "install", "-r", "requirements.txt")
}

Invoke-ProjectPython -Runner $runner -Arguments @("qa_core_flow.py")
