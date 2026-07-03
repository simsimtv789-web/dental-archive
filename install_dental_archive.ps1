param(
    [string]$PayloadZip = "",
    [string]$InstallDir = "",
    [switch]$NoDesktopShortcut,
    [switch]$NoStartMenuShortcut,
    [switch]$NoRegistry,
    [switch]$SkipDataDirs,
    [switch]$LaunchAfterInstall
)

$ErrorActionPreference = "Stop"

if ([string]::IsNullOrWhiteSpace($PayloadZip)) {
    $PayloadZip = Join-Path $PSScriptRoot "DentalArchiveApp.zip"
}
if ([string]::IsNullOrWhiteSpace($InstallDir)) {
    $InstallDir = Join-Path $env:LOCALAPPDATA "Programs\DentalArchive"
}

$PayloadZip = [System.IO.Path]::GetFullPath($PayloadZip)
$InstallDir = [System.IO.Path]::GetFullPath($InstallDir)
$AppName = "Dental Archive"
$ExeName = "DentalArchive.exe"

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

function Get-RunningInstalledProcesses {
    param([Parameter(Mandatory = $true)][string]$TargetDir)

    if (-not (Test-Path -LiteralPath $TargetDir)) {
        return @()
    }

    $normalizedTarget = Get-NormalizedPath -Path $TargetDir
    return @(
        Get-Process -ErrorAction SilentlyContinue |
            Where-Object {
                try {
                    $_.Path -and (Test-PathInsideOrEqual -Path $_.Path -Parent $normalizedTarget)
                }
                catch {
                    $false
                }
            }
    )
}

function Stop-InstalledApp {
    param([Parameter(Mandatory = $true)][string]$TargetDir)

    $runningProcesses = Get-RunningInstalledProcesses -TargetDir $TargetDir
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

function New-Shortcut {
    param(
        [Parameter(Mandatory = $true)][string]$ShortcutPath,
        [Parameter(Mandatory = $true)][string]$TargetPath,
        [Parameter(Mandatory = $true)][string]$WorkingDirectory,
        [string]$Description = ""
    )

    $parent = Split-Path -Parent $ShortcutPath
    if (-not (Test-Path -LiteralPath $parent)) {
        New-Item -ItemType Directory -Path $parent -Force | Out-Null
    }

    $shell = New-Object -ComObject WScript.Shell
    $shortcut = $shell.CreateShortcut($ShortcutPath)
    $shortcut.TargetPath = $TargetPath
    $shortcut.WorkingDirectory = $WorkingDirectory
    $shortcut.IconLocation = "$TargetPath,0"
    $shortcut.Description = $Description
    $shortcut.Save()
}

function Get-DirectorySizeKb {
    param([Parameter(Mandatory = $true)][string]$Path)

    if (-not (Test-Path -LiteralPath $Path)) {
        return 0
    }

    $bytes = (
        Get-ChildItem -LiteralPath $Path -Recurse -Force -File -ErrorAction SilentlyContinue |
            Measure-Object -Property Length -Sum
    ).Sum
    if ($null -eq $bytes) {
        $bytes = 0
    }
    return [Math]::Max(1, [int]([Math]::Ceiling($bytes / 1KB)))
}

if (-not (Test-Path -LiteralPath $PayloadZip)) {
    throw "설치 패키지 ZIP을 찾을 수 없습니다: $PayloadZip"
}

$tempRoot = Join-Path $env:TEMP ("DentalArchiveInstall_" + [Guid]::NewGuid().ToString("N"))
$settingsBackup = Join-Path $env:TEMP ("DentalArchiveSettings_" + [Guid]::NewGuid().ToString("N") + ".json")
$hadExistingSettings = $false

try {
    New-Item -ItemType Directory -Path $tempRoot -Force | Out-Null
    Expand-Archive -LiteralPath $PayloadZip -DestinationPath $tempRoot -Force

    $sourceDir = Join-Path $tempRoot "DentalArchive"
    if (-not (Test-Path -LiteralPath (Join-Path $sourceDir $ExeName))) {
        $sourceDir = $tempRoot
    }
    if (-not (Test-Path -LiteralPath (Join-Path $sourceDir $ExeName))) {
        throw "설치 패키지 안에서 $ExeName 파일을 찾을 수 없습니다."
    }

    Stop-InstalledApp -TargetDir $InstallDir

    $existingSettings = Join-Path $InstallDir "dental_archive_settings.json"
    if (Test-Path -LiteralPath $existingSettings) {
        Copy-Item -LiteralPath $existingSettings -Destination $settingsBackup -Force
        $hadExistingSettings = $true
    }

    if (Test-Path -LiteralPath $InstallDir) {
        Remove-Item -LiteralPath $InstallDir -Recurse -Force
    }
    New-Item -ItemType Directory -Path $InstallDir -Force | Out-Null
    Copy-Item -Path (Join-Path $sourceDir "*") -Destination $InstallDir -Recurse -Force

    if ($hadExistingSettings) {
        Copy-Item -LiteralPath $settingsBackup -Destination (Join-Path $InstallDir "dental_archive_settings.json") -Force
    }

    $exePath = Join-Path $InstallDir $ExeName
    if (-not (Test-Path -LiteralPath $exePath)) {
        throw "설치 후 실행 파일을 찾을 수 없습니다: $exePath"
    }

    if (-not $SkipDataDirs) {
        foreach ($dataDir in @("C:\Dental_Archive", "C:\Dental_Archive\Images", "C:\Dental_Archive\Attachments", "C:\Dental_Archive\Exports")) {
            try {
                New-Item -ItemType Directory -Path $dataDir -Force | Out-Null
            }
            catch {
                Write-Warning "데이터 폴더를 미리 만들지 못했습니다. 앱 실행 후 설정에서 저장 위치를 확인하세요: $dataDir"
            }
        }
    }

    if (-not $NoDesktopShortcut) {
        $desktopPath = [Environment]::GetFolderPath("DesktopDirectory")
        if (-not [string]::IsNullOrWhiteSpace($desktopPath)) {
            New-Shortcut `
                -ShortcutPath (Join-Path $desktopPath "$AppName.lnk") `
                -TargetPath $exePath `
                -WorkingDirectory $InstallDir `
                -Description "$AppName 실행"
        }
    }

    if (-not $NoStartMenuShortcut) {
        $startMenuDir = Join-Path $env:APPDATA "Microsoft\Windows\Start Menu\Programs\Dental Archive"
        New-Shortcut `
            -ShortcutPath (Join-Path $startMenuDir "$AppName.lnk") `
            -TargetPath $exePath `
            -WorkingDirectory $InstallDir `
            -Description "$AppName 실행"

        $uninstallScript = Join-Path $InstallDir "uninstall_dental_archive.ps1"
        if (Test-Path -LiteralPath $uninstallScript) {
            New-Shortcut `
                -ShortcutPath (Join-Path $startMenuDir "Dental Archive 제거.lnk") `
                -TargetPath "powershell.exe" `
                -WorkingDirectory $InstallDir `
                -Description "$AppName 제거"
            $shell = New-Object -ComObject WScript.Shell
            $uninstallShortcut = $shell.CreateShortcut((Join-Path $startMenuDir "Dental Archive 제거.lnk"))
            $uninstallShortcut.TargetPath = "powershell.exe"
            $uninstallShortcut.Arguments = "-NoProfile -ExecutionPolicy Bypass -File `"$uninstallScript`""
            $uninstallShortcut.WorkingDirectory = $InstallDir
            $uninstallShortcut.IconLocation = "$exePath,0"
            $uninstallShortcut.Description = "$AppName 제거"
            $uninstallShortcut.Save()
        }
    }

    if (-not $NoRegistry) {
        $uninstallScript = Join-Path $InstallDir "uninstall_dental_archive.ps1"
        if (Test-Path -LiteralPath $uninstallScript) {
            $uninstallKey = "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\DentalArchive"
            New-Item -Path $uninstallKey -Force | Out-Null
            Set-ItemProperty -Path $uninstallKey -Name "DisplayName" -Value $AppName
            Set-ItemProperty -Path $uninstallKey -Name "DisplayVersion" -Value (Get-Date -Format "yyyy.MM.dd")
            Set-ItemProperty -Path $uninstallKey -Name "Publisher" -Value "Dental Archive"
            Set-ItemProperty -Path $uninstallKey -Name "InstallLocation" -Value $InstallDir
            Set-ItemProperty -Path $uninstallKey -Name "DisplayIcon" -Value "$exePath,0"
            Set-ItemProperty -Path $uninstallKey -Name "UninstallString" -Value "powershell.exe -NoProfile -ExecutionPolicy Bypass -File `"$uninstallScript`""
            Set-ItemProperty -Path $uninstallKey -Name "QuietUninstallString" -Value "powershell.exe -NoProfile -ExecutionPolicy Bypass -File `"$uninstallScript`" -Quiet"
            Set-ItemProperty -Path $uninstallKey -Name "NoModify" -Type DWord -Value 1
            Set-ItemProperty -Path $uninstallKey -Name "NoRepair" -Type DWord -Value 1
            Set-ItemProperty -Path $uninstallKey -Name "EstimatedSize" -Type DWord -Value (Get-DirectorySizeKb -Path $InstallDir)
        }
    }

    Write-Host ""
    Write-Host "Dental Archive 설치가 완료되었습니다."
    Write-Host "설치 위치: $InstallDir"
    Write-Host "실행 파일: $exePath"

    if ($LaunchAfterInstall) {
        Start-Process -FilePath $exePath -WorkingDirectory $InstallDir
    }
}
finally {
    if (Test-Path -LiteralPath $tempRoot) {
        Remove-Item -LiteralPath $tempRoot -Recurse -Force -ErrorAction SilentlyContinue
    }
    if (Test-Path -LiteralPath $settingsBackup) {
        Remove-Item -LiteralPath $settingsBackup -Force -ErrorAction SilentlyContinue
    }
}
