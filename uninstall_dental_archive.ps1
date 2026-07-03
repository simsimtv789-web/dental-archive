param(
    [switch]$RemoveData,
    [switch]$Quiet
)

$ErrorActionPreference = "Stop"

$AppName = "Dental Archive"
$InstallDir = [System.IO.Path]::GetFullPath($PSScriptRoot)
$ExePath = Join-Path $InstallDir "DentalArchive.exe"

function Get-NormalizedPath {
    param([Parameter(Mandatory = $true)][string]$Path)
    return [System.IO.Path]::GetFullPath($Path).TrimEnd(
        [char[]]@(
            [System.IO.Path]::DirectorySeparatorChar,
            [System.IO.Path]::AltDirectorySeparatorChar
        )
    )
}

function Test-PathInsideOrEqual {
    param(
        [Parameter(Mandatory = $true)][string]$Path,
        [Parameter(Mandatory = $true)][string]$Parent
    )

    $fullPath = Get-NormalizedPath -Path $Path
    $fullParent = Get-NormalizedPath -Path $Parent
    return (
        $fullPath.Equals($fullParent, [System.StringComparison]::OrdinalIgnoreCase) -or
        $fullPath.StartsWith(
            $fullParent + [System.IO.Path]::DirectorySeparatorChar,
            [System.StringComparison]::OrdinalIgnoreCase
        )
    )
}

function Stop-InstalledApp {
    if (-not (Test-Path -LiteralPath $InstallDir)) {
        return
    }

    $runningProcesses = @(
        Get-Process -ErrorAction SilentlyContinue |
            Where-Object {
                try {
                    $_.Path -and (Test-PathInsideOrEqual -Path $_.Path -Parent $InstallDir)
                }
                catch {
                    $false
                }
            }
    )

    foreach ($process in $runningProcesses) {
        try {
            if ($process.MainWindowHandle -ne 0) {
                $null = $process.CloseMainWindow()
                $null = $process.WaitForExit(3000)
            }
        }
        catch {
        }

        try {
            if (-not $process.HasExited) {
                Stop-Process -Id $process.Id -Force -ErrorAction SilentlyContinue
            }
        }
        catch {
        }
    }
}

Stop-InstalledApp
Set-Location $env:TEMP

$desktopPath = [Environment]::GetFolderPath("DesktopDirectory")
if (-not [string]::IsNullOrWhiteSpace($desktopPath)) {
    Remove-Item -LiteralPath (Join-Path $desktopPath "$AppName.lnk") -Force -ErrorAction SilentlyContinue
}

$startMenuDir = Join-Path $env:APPDATA "Microsoft\Windows\Start Menu\Programs\Dental Archive"
Remove-Item -LiteralPath $startMenuDir -Recurse -Force -ErrorAction SilentlyContinue

$uninstallKey = "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\DentalArchive"
Remove-Item -Path $uninstallKey -Recurse -Force -ErrorAction SilentlyContinue

if (Test-Path -LiteralPath $InstallDir) {
    Remove-Item -LiteralPath $InstallDir -Recurse -Force -ErrorAction SilentlyContinue
}

if ($RemoveData) {
    Remove-Item -LiteralPath "C:\Dental_Archive" -Recurse -Force -ErrorAction SilentlyContinue
}

if (-not $Quiet) {
    Write-Host ""
    Write-Host "$AppName 제거가 완료되었습니다."
    if (-not $RemoveData) {
        Write-Host "개인 데이터는 보존되었습니다: C:\Dental_Archive"
    }
}
