param(
    [switch]$SkipInstall,
    [switch]$ForceCloseRunningApp,
    [switch]$SkipAutoCheck,
    [switch]$SkipCoreFlowQa,
    [switch]$NoDesktopShortcut,
    [string]$PythonPath = "",
    [string]$ShortcutName = "Dental Archive"
)

$ErrorActionPreference = "Stop"
$script:ProjectRoot = (Resolve-Path -LiteralPath $PSScriptRoot).Path
Set-Location $script:ProjectRoot

$script:DistAppPath = Join-Path $script:ProjectRoot "dist\DentalArchive"
$script:BuildAppPath = Join-Path $script:ProjectRoot "build\DentalArchive"
$script:PreservedSettingsDir = Join-Path $script:ProjectRoot "build\_preserved_settings"

function Resolve-PythonRunner {
    if (-not [string]::IsNullOrWhiteSpace($PythonPath)) {
        if (-not (Test-Path -LiteralPath $PythonPath)) {
            throw "지정한 Python 경로를 찾을 수 없습니다: $PythonPath"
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

    throw "Python을 찾을 수 없습니다. Python 설치 후 다시 실행해 주세요."
}

$script:PythonRunner = Resolve-PythonRunner

function Invoke-ProjectPython {
    param(
        [Parameter(Mandatory = $true)]
        [string[]]$Arguments
    )

    if ($script:PythonRunner.UseLauncher) {
        & $script:PythonRunner.Path -3 @Arguments
    }
    else {
        & $script:PythonRunner.Path @Arguments
    }
}

function Get-NormalizedPath {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Path
    )

    return [System.IO.Path]::GetFullPath($Path).TrimEnd(
        [char[]]@(
            [System.IO.Path]::DirectorySeparatorChar,
            [System.IO.Path]::AltDirectorySeparatorChar
        )
    )
}

function Test-PathInsideOrEqual {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Path,
        [Parameter(Mandatory = $true)]
        [string]$Parent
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

function Assert-ProjectChildPath {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Path,
        [Parameter(Mandatory = $true)]
        [string]$Label
    )

    if (-not (Test-PathInsideOrEqual -Path $Path -Parent $script:ProjectRoot)) {
        throw "$Label 경로가 프로젝트 폴더 밖입니다. 안전을 위해 삭제하지 않습니다: $Path"
    }

    if ((Get-NormalizedPath -Path $Path).Equals(
            (Get-NormalizedPath -Path $script:ProjectRoot),
            [System.StringComparison]::OrdinalIgnoreCase
        )) {
        throw "$Label 경로가 프로젝트 루트입니다. 안전을 위해 삭제하지 않습니다: $Path"
    }
}

function Get-RunningDistAppProcesses {
    if (-not (Test-Path -LiteralPath $script:DistAppPath)) {
        return @()
    }

    $resolvedDistPath = Get-NormalizedPath -Path $script:DistAppPath
    return @(
        Get-Process -ErrorAction SilentlyContinue |
            Where-Object {
                try {
                    $_.Path -and (
                        (Get-NormalizedPath -Path $_.Path).Equals(
                            $resolvedDistPath,
                            [System.StringComparison]::OrdinalIgnoreCase
                        ) -or
                        (Get-NormalizedPath -Path $_.Path).StartsWith(
                            $resolvedDistPath + [System.IO.Path]::DirectorySeparatorChar,
                            [System.StringComparison]::OrdinalIgnoreCase
                        )
                    )
                }
                catch {
                    $false
                }
            }
    )
}

function Format-ProcessList {
    param(
        [object[]]$Processes
    )

    if (-not $Processes -or $Processes.Count -eq 0) {
        return ""
    }

    return ($Processes | ForEach-Object { "$($_.ProcessName) (PID $($_.Id))" }) -join ", "
}

function Stop-RunningDistAppsIfNeeded {
    $runningDistProcesses = Get-RunningDistAppProcesses
    if ($runningDistProcesses.Count -eq 0) {
        return
    }

    if ($ForceCloseRunningApp) {
        Write-Host "실행 중인 DentalArchive.exe를 종료합니다."
        $runningDistProcesses | Stop-Process -Force -ErrorAction SilentlyContinue
        foreach ($process in $runningDistProcesses) {
            try {
                $process.WaitForExit(3000) | Out-Null
            }
            catch {
            }
        }
        Start-Sleep -Milliseconds 800
        return
    }

    $processList = Format-ProcessList -Processes $runningDistProcesses
    throw "DentalArchive.exe가 실행 중이라 dist 폴더가 잠겨 있습니다. 앱을 닫고 다시 실행하세요. 실행 중인 프로세스: $processList. 자동 종료 후 빌드하려면: powershell -ExecutionPolicy Bypass -File .\build_exe.ps1 -SkipInstall -ForceCloseRunningApp"
}

function Clear-ReadOnlyAttributes {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Path
    )

    if (-not (Test-Path -LiteralPath $Path)) {
        return
    }

    $items = @()
    $rootItem = Get-Item -LiteralPath $Path -Force -ErrorAction SilentlyContinue
    if ($rootItem) {
        $items += $rootItem
    }
    $items += @(Get-ChildItem -LiteralPath $Path -Recurse -Force -ErrorAction SilentlyContinue)

    foreach ($item in $items) {
        try {
            if (($item.Attributes -band [System.IO.FileAttributes]::ReadOnly) -ne 0) {
                $item.Attributes = $item.Attributes -band (-bnot [System.IO.FileAttributes]::ReadOnly)
            }
        }
        catch {
        }
    }
}

function Remove-DirectoryWithRetry {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Path,
        [Parameter(Mandatory = $true)]
        [string]$Label,
        [int]$MaxAttempts = 6
    )

    if (-not (Test-Path -LiteralPath $Path)) {
        return
    }

    Assert-ProjectChildPath -Path $Path -Label $Label

    $lastError = ""
    for ($attempt = 1; $attempt -le $MaxAttempts; $attempt++) {
        if (Test-PathInsideOrEqual -Path $Path -Parent $script:DistAppPath) {
            Stop-RunningDistAppsIfNeeded
        }

        try {
            Clear-ReadOnlyAttributes -Path $Path
            Remove-Item -LiteralPath $Path -Recurse -Force -ErrorAction Stop
            return
        }
        catch {
            $lastError = $_.Exception.Message
            if ($attempt -lt $MaxAttempts) {
                Write-Warning "$Label 삭제 실패. 잠금이 풀릴 때까지 잠시 기다린 뒤 재시도합니다. ($attempt/$MaxAttempts)"
                Start-Sleep -Seconds ([Math]::Min($attempt, 4))
            }
        }
    }

    $message = @"
$Label 삭제에 실패했습니다: $Path
마지막 오류: $lastError

해결 순서:
1. DentalArchive.exe가 켜져 있으면 완전히 종료하세요.
2. 파일 탐색기에서 dist 또는 build 폴더를 열어둔 창과 미리보기 패널을 닫으세요.
3. 자동 종료까지 맡기려면 아래 명령으로 다시 실행하세요.
   powershell -ExecutionPolicy Bypass -File .\build_exe.ps1 -SkipInstall -ForceCloseRunningApp
4. '_imaging...pyd' 같은 파일이 계속 Access denied라면 Windows가 파일을 붙잡은 상태일 수 있으니 재부팅 후 다시 빌드하세요.
"@
    throw $message
}

function Save-ExistingDistSettings {
    $settingsPath = Join-Path $script:DistAppPath "dental_archive_settings.json"
    if (-not (Test-Path -LiteralPath $settingsPath)) {
        return $null
    }

    New-Item -ItemType Directory -Path $script:PreservedSettingsDir -Force | Out-Null
    $preservedPath = Join-Path $script:PreservedSettingsDir "dental_archive_settings.json"
    Copy-Item -LiteralPath $settingsPath -Destination $preservedPath -Force
    Write-Host "기존 exe 설정 파일을 임시 보관했습니다."
    return $preservedPath
}

function Restore-ExistingDistSettings {
    param(
        [string]$PreservedPath
    )

    if ([string]::IsNullOrWhiteSpace($PreservedPath)) {
        return
    }
    if (-not (Test-Path -LiteralPath $PreservedPath)) {
        return
    }

    $targetPath = Join-Path $script:DistAppPath "dental_archive_settings.json"
    Copy-Item -LiteralPath $PreservedPath -Destination $targetPath -Force
    Write-Host "기존 exe 설정 파일을 새 빌드 폴더에 복원했습니다."
}

function Invoke-CheckedPowerShellScript {
    param(
        [Parameter(Mandatory = $true)]
        [string]$ScriptPath,
        [string[]]$Arguments = @()
    )

    if (-not (Test-Path -LiteralPath $ScriptPath)) {
        throw "점검 스크립트를 찾을 수 없습니다: $ScriptPath"
    }

    & powershell.exe -NoProfile -ExecutionPolicy Bypass -File $ScriptPath @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "점검 스크립트가 실패했습니다: $ScriptPath"
    }
}

function Invoke-PostBuildChecks {
    if ($SkipAutoCheck) {
        Write-Host "빌드 후 자동 점검을 건너뜁니다."
        return
    }

    Write-Host ""
    Write-Host "빌드 산출물 자동 점검을 실행합니다."
    $qaCheckArgs = @()
    if (-not $script:PythonRunner.UseLauncher) {
        $qaCheckArgs += @("-PythonPath", $script:PythonRunner.Path)
    }
    Invoke-CheckedPowerShellScript -ScriptPath (Join-Path $script:ProjectRoot "qa_check.ps1") -Arguments $qaCheckArgs

    if ($SkipCoreFlowQa) {
        Write-Host "핵심 플로우 QA를 건너뜁니다."
        return
    }

    Write-Host ""
    Write-Host "핵심 플로우 QA를 실행합니다."
    $coreQaArgs = @("-SkipInstall")
    if (-not $script:PythonRunner.UseLauncher) {
        $coreQaArgs += @("-PythonPath", $script:PythonRunner.Path)
    }
    Invoke-CheckedPowerShellScript -ScriptPath (Join-Path $script:ProjectRoot "qa_core_flow.ps1") -Arguments $coreQaArgs
}

function New-DesktopShortcut {
    param(
        [Parameter(Mandatory = $true)]
        [string]$ExePath,
        [Parameter(Mandatory = $true)]
        [string]$Name
    )

    $safeName = ($Name -replace '[<>:"/\\|?*]', '').Trim()
    if ([string]::IsNullOrWhiteSpace($safeName)) {
        $safeName = "Dental Archive"
    }

    $desktopPath = [Environment]::GetFolderPath("DesktopDirectory")
    if ([string]::IsNullOrWhiteSpace($desktopPath)) {
        throw "바탕화면 경로를 찾을 수 없습니다."
    }

    $shortcutPath = Join-Path $desktopPath "$safeName.lnk"
    $shell = New-Object -ComObject WScript.Shell
    $shortcut = $shell.CreateShortcut($shortcutPath)
    $shortcut.TargetPath = $ExePath
    $shortcut.WorkingDirectory = Split-Path -Parent $ExePath
    $shortcut.IconLocation = "$ExePath,0"
    $shortcut.Description = "Dental Archive 실행"
    $shortcut.Save()
    return $shortcutPath
}

Write-Host "Dental Archive 실행파일 빌드를 시작합니다."

if (-not $SkipInstall) {
    Write-Host "필요한 라이브러리를 설치/확인합니다."
    Invoke-ProjectPython -Arguments @("-m", "pip", "install", "-r", "requirements.txt")
    Invoke-ProjectPython -Arguments @("-m", "pip", "install", "-r", "requirements-build.txt")
}

$preservedSettingsPath = Save-ExistingDistSettings

Stop-RunningDistAppsIfNeeded
Remove-DirectoryWithRetry -Path $script:DistAppPath -Label "dist 앱 폴더"
Remove-DirectoryWithRetry -Path $script:BuildAppPath -Label "build 앱 폴더"

Write-Host "PyInstaller로 실행파일을 생성합니다."
Invoke-ProjectPython -Arguments @("-m", "PyInstaller", "--noconfirm", "--clean", "DentalArchive.spec")

$exePath = Join-Path $script:DistAppPath "DentalArchive.exe"
if (-not (Test-Path -LiteralPath $exePath)) {
    throw "실행파일 생성에 실패했습니다: $exePath"
}

$exeItem = Get-Item -LiteralPath $exePath
if ($exeItem.Length -lt 1024KB) {
    throw "실행파일 크기가 비정상적으로 작습니다: $($exeItem.Length) bytes"
}

$themePath = Join-Path $script:DistAppPath "_internal\customtkinter\assets\themes\blue.json"
if (-not (Test-Path -LiteralPath $themePath)) {
    throw "CustomTkinter 테마 파일이 빌드 결과에 없습니다: $themePath"
}

$iconPath = Join-Path $script:DistAppPath "_internal\assets\app_icon.ico"
if (-not (Test-Path -LiteralPath $iconPath)) {
    throw "앱 아이콘 파일이 빌드 결과에 없습니다: $iconPath"
}

Restore-ExistingDistSettings -PreservedPath $preservedSettingsPath

if (Test-Path -LiteralPath $script:PreservedSettingsDir) {
    Remove-DirectoryWithRetry -Path $script:PreservedSettingsDir -Label "임시 설정 보관 폴더"
}

Invoke-PostBuildChecks

$shortcutPath = $null
if ($NoDesktopShortcut) {
    Write-Host "바탕화면 바로가기 생성을 건너뜁니다."
}
else {
    try {
        $shortcutPath = New-DesktopShortcut -ExePath $exePath -Name $ShortcutName
        Write-Host "바탕화면 바로가기: $shortcutPath"
    }
    catch {
        Write-Warning "바탕화면 바로가기 생성에 실패했습니다. 앱 빌드는 성공했습니다. 오류: $($_.Exception.Message)"
    }
}

Write-Host ""
Write-Host "완료되었습니다."
Write-Host "실행파일: $exePath"
if ($shortcutPath) {
    Write-Host "바로가기: $shortcutPath"
}
Write-Host ""
Write-Host "소스 수정 후 업데이트하려면 앱을 닫고 이 빌드 스크립트를 다시 실행하면 됩니다."
