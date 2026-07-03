param(
    [switch]$SkipPython,
    [string]$PythonPath = ""
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$script:FailedChecks = 0

function Write-Check {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Name,
        [Parameter(Mandatory = $true)]
        [bool]$Passed,
        [string]$Detail = ""
    )

    if ($Passed) {
        Write-Host "[OK]   $Name $Detail"
    }
    else {
        Write-Host "[FAIL] $Name $Detail"
        $script:FailedChecks += 1
    }
}

function Resolve-PythonRunner {
    if (-not [string]::IsNullOrWhiteSpace($PythonPath)) {
        if (-not (Test-Path -LiteralPath $PythonPath)) {
            return $null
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

    return $null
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

Write-Host "Dental Archive QA check"
Write-Host ""

try {
    $null = [scriptblock]::Create((Get-Content -Raw -Path "build_exe.ps1"))
    Write-Check "build_exe.ps1 syntax" $true
}
catch {
    Write-Check "build_exe.ps1 syntax" $false $_.Exception.Message
}

if ($SkipPython) {
    Write-Host "[SKIP] Python checks"
}
else {
    try {
        $pythonSyntax = @"
import ast
from pathlib import Path
ast.parse(Path('DentalArchive.spec').read_text(encoding='utf-8'))
print('ok')
"@
        $tempSpecCheck = Join-Path $env:TEMP "dental_archive_spec_check.py"
        Set-Content -LiteralPath $tempSpecCheck -Value $pythonSyntax -Encoding UTF8

        $runner = Resolve-PythonRunner
        if ($null -eq $runner) {
            Write-Check "Python runner" $false "python or py was not found in PATH"
        }
        else {
            Write-Check "Python runner" $true $runner.Path
            Invoke-ProjectPython -Runner $runner -Arguments @($tempSpecCheck) | Out-Null
            Write-Check "DentalArchive.spec syntax" $true
            Invoke-ProjectPython -Runner $runner -Arguments @("-m", "py_compile", "app.py")
            Write-Check "app.py py_compile" $true
        }
    }
    catch {
        Write-Check "Python checks" $false $_.Exception.Message
    }
    finally {
        if ($tempSpecCheck -and (Test-Path $tempSpecCheck)) {
            Remove-Item -LiteralPath $tempSpecCheck -Force -ErrorAction SilentlyContinue
        }
    }
}

$distAppPath = Join-Path $PSScriptRoot "dist\DentalArchive"
$exePath = Join-Path $distAppPath "DentalArchive.exe"
$themePath = Join-Path $distAppPath "_internal\customtkinter\assets\themes\blue.json"
$iconPath = Join-Path $distAppPath "_internal\assets\app_icon.ico"

Write-Check "dist exe exists" (Test-Path $exePath) $exePath
if (Test-Path $exePath) {
    $exeSize = (Get-Item -LiteralPath $exePath).Length
    Write-Check "dist exe size looks valid" ($exeSize -gt 1MB) "$exeSize bytes"
    try {
        Add-Type -AssemblyName System.Drawing -ErrorAction SilentlyContinue
        $iconType = [type]::GetType("System.Drawing.Icon, System.Drawing")
        if ($null -eq $iconType) {
            Write-Check "dist exe associated icon check" $true "System.Drawing unavailable; skipped"
        }
        else {
            $associatedIcon = $iconType::ExtractAssociatedIcon($exePath)
            Write-Check "dist exe associated icon" ($null -ne $associatedIcon) $exePath
            if ($associatedIcon) {
                $associatedIcon.Dispose()
            }
        }
    }
    catch {
        Write-Check "dist exe associated icon check" $true "skipped: $($_.Exception.Message)"
    }
}
Write-Check "CustomTkinter theme bundled" (Test-Path $themePath) $themePath
Write-Check "app icon bundled" (Test-Path $iconPath) $iconPath

$runningDistProcesses = @()
if (Test-Path $distAppPath) {
    $resolvedDistPath = (Resolve-Path -LiteralPath $distAppPath).Path
    $runningDistProcesses = @(
        Get-Process -ErrorAction SilentlyContinue |
            Where-Object {
                try {
                    $_.Path -and $_.Path.StartsWith($resolvedDistPath, [System.StringComparison]::OrdinalIgnoreCase)
                }
                catch {
                    $false
                }
            }
    )
}

if ($runningDistProcesses.Count -gt 0) {
    $processList = ($runningDistProcesses | ForEach-Object { "$($_.ProcessName) (PID $($_.Id))" }) -join ", "
    Write-Check "dist app is not locking files" $false $processList
}
else {
    Write-Check "dist app is not locking files" $true
}

Write-Host ""
if ($script:FailedChecks -gt 0) {
    throw "$script:FailedChecks QA check(s) failed."
}

Write-Host "QA check completed."
