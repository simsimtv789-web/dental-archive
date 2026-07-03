param(
    [switch]$SkipExeBuild,
    [switch]$SkipInstall,
    [switch]$ForceCloseRunningApp,
    [switch]$IncludeCurrentSettings,
    [switch]$KeepStaging,
    [string]$PythonPath = "",
    [string]$Version = ""
)

$ErrorActionPreference = "Stop"
$script:ProjectRoot = (Resolve-Path -LiteralPath $PSScriptRoot).Path
Set-Location $script:ProjectRoot

if ([string]::IsNullOrWhiteSpace($Version)) {
    $Version = Get-Date -Format "yyyy.MM.dd.HHmm"
}

$distAppPath = Join-Path $script:ProjectRoot "dist\DentalArchive"
$exePath = Join-Path $distAppPath "DentalArchive.exe"
$themePath = Join-Path $distAppPath "_internal\customtkinter\assets\themes\blue.json"
$appIconPath = Join-Path $script:ProjectRoot "assets\app_icon.ico"
$installerOutputDir = Join-Path $script:ProjectRoot "installer\output"
$setupName = "DentalArchive_Setup_$($Version -replace '[^\dA-Za-z_.-]', '_').exe"
$setupPath = Join-Path $installerOutputDir $setupName
$tempRoot = Join-Path $env:TEMP ("DentalArchiveInstallerBuild_" + [Guid]::NewGuid().ToString("N"))
$payloadRoot = Join-Path $tempRoot "payload"
$payloadAppDir = Join-Path $payloadRoot "DentalArchive"
$stagingDir = Join-Path $tempRoot "staging"
$payloadZip = Join-Path $stagingDir "DentalArchiveApp.zip"
$installerSourcePath = Join-Path $stagingDir "DentalArchiveSetup.cs"
$stagedInstallScriptPath = Join-Path $stagingDir "install_dental_archive.ps1"
$installScriptPath = Join-Path $script:ProjectRoot "install_dental_archive.ps1"
$uninstallScriptPath = Join-Path $script:ProjectRoot "uninstall_dental_archive.ps1"

function Invoke-Checked {
    param(
        [Parameter(Mandatory = $true)][string]$FilePath,
        [string[]]$Arguments = @()
    )

    & $FilePath @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "명령 실행에 실패했습니다: $FilePath $($Arguments -join ' ')"
    }
}

function Remove-DirectoryIfExists {
    param(
        [Parameter(Mandatory = $true)][string]$Path,
        [int]$MaxAttempts = 5,
        [switch]$Quiet
    )

    if (-not (Test-Path -LiteralPath $Path)) {
        return
    }

    $lastError = ""
    for ($attempt = 1; $attempt -le $MaxAttempts; $attempt++) {
        try {
            Remove-Item -LiteralPath $Path -Recurse -Force -ErrorAction Stop
            return
        }
        catch {
            $lastError = $_.Exception.Message
            if ($attempt -lt $MaxAttempts) {
                Start-Sleep -Milliseconds (400 * $attempt)
            }
        }
    }

    if (-not $Quiet) {
        throw "폴더 삭제에 실패했습니다: $Path`n$lastError"
    }
    Write-Warning "임시 폴더 삭제를 건너뜁니다. Windows가 파일을 잠시 붙잡고 있을 수 있습니다: $Path"
}

function Get-CSharpCompiler {
    $command = Get-Command csc.exe -ErrorAction SilentlyContinue
    if ($command) {
        return $command.Source
    }

    $candidatePaths = @(
        "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe",
        "$env:WINDIR\Microsoft.NET\Framework\v4.0.30319\csc.exe",
        "$env:WINDIR\Microsoft.NET\Framework64\v3.5\csc.exe",
        "$env:WINDIR\Microsoft.NET\Framework\v3.5\csc.exe"
    )
    foreach ($candidatePath in $candidatePaths) {
        if (Test-Path -LiteralPath $candidatePath) {
            return $candidatePath
        }
    }

    throw ".NET Framework C# 컴파일러(csc.exe)를 찾을 수 없습니다."
}

function Assert-InstallerPrerequisites {
    if (-not (Test-Path -LiteralPath $installScriptPath)) {
        throw "설치 스크립트를 찾을 수 없습니다: $installScriptPath"
    }
    if (-not (Test-Path -LiteralPath $uninstallScriptPath)) {
        throw "제거 스크립트를 찾을 수 없습니다: $uninstallScriptPath"
    }
    if (-not (Test-Path -LiteralPath $appIconPath)) {
        throw "앱 아이콘 파일을 찾을 수 없습니다: $appIconPath"
    }
    $null = Get-CSharpCompiler
}

function Invoke-ExeBuildIfNeeded {
    if ($SkipExeBuild) {
        Write-Host "기존 dist 빌드를 사용합니다."
        return
    }

    $buildArgs = @("-NoDesktopShortcut")
    if ($SkipInstall) {
        $buildArgs += "-SkipInstall"
    }
    if ($ForceCloseRunningApp) {
        $buildArgs += "-ForceCloseRunningApp"
    }
    if (-not [string]::IsNullOrWhiteSpace($PythonPath)) {
        $buildArgs += @("-PythonPath", $PythonPath)
    }

    Write-Host "설치 패키지에 넣을 exe를 먼저 빌드합니다."
    Invoke-Checked -FilePath "powershell.exe" -Arguments (@("-NoProfile", "-ExecutionPolicy", "Bypass", "-File", (Join-Path $script:ProjectRoot "build_exe.ps1")) + $buildArgs)
}

function Assert-DistReady {
    if (-not (Test-Path -LiteralPath $exePath)) {
        throw "실행파일이 없습니다. 먼저 build_exe.ps1을 실행하거나 -SkipExeBuild 옵션을 빼고 다시 실행하세요: $exePath"
    }
    if (-not (Test-Path -LiteralPath $themePath)) {
        throw "CustomTkinter 테마 파일이 없습니다. exe 빌드를 다시 실행하세요: $themePath"
    }
    if (-not (Test-Path -LiteralPath (Join-Path $distAppPath "_internal\assets\app_icon.ico"))) {
        throw "앱 아이콘 파일이 dist 빌드에 없습니다. exe 빌드를 다시 실행하세요."
    }
}

function New-CleanPayload {
    New-Item -ItemType Directory -Path $payloadRoot, $stagingDir, $installerOutputDir -Force | Out-Null
    Copy-Item -LiteralPath $distAppPath -Destination $payloadRoot -Recurse -Force
    Copy-Item -LiteralPath $uninstallScriptPath -Destination (Join-Path $payloadAppDir "uninstall_dental_archive.ps1") -Force

    if (-not $IncludeCurrentSettings) {
        "{}" | Set-Content -LiteralPath (Join-Path $payloadAppDir "dental_archive_settings.json") -Encoding UTF8
    }

    Compress-Archive -LiteralPath $payloadAppDir -DestinationPath $payloadZip -Force
    Copy-Item -LiteralPath $installScriptPath -Destination $stagedInstallScriptPath -Force
}

function New-InstallerBootstrapperSource {
    @'
using System;
using System.Diagnostics;
using System.IO;
using System.Reflection;
using System.Windows.Forms;

internal static class DentalArchiveSetup
{
    private const string AppName = "Dental Archive";
    private const string PayloadResourceName = "DentalArchiveApp.zip";
    private const string ScriptResourceName = "install_dental_archive.ps1";

    [STAThread]
    private static int Main()
    {
        string tempDir = Path.Combine(Path.GetTempPath(), "DentalArchiveSetup_" + Guid.NewGuid().ToString("N"));

        try
        {
            Directory.CreateDirectory(tempDir);
            string payloadZip = Path.Combine(tempDir, PayloadResourceName);
            string installScript = Path.Combine(tempDir, ScriptResourceName);

            WriteResource(PayloadResourceName, payloadZip);
            WriteResource(ScriptResourceName, installScript);

            ProcessStartInfo startInfo = new ProcessStartInfo();
            startInfo.FileName = "powershell.exe";
            startInfo.Arguments =
                "-NoProfile -ExecutionPolicy Bypass -File " +
                Quote(installScript) +
                " -PayloadZip " +
                Quote(payloadZip);
            startInfo.UseShellExecute = false;
            startInfo.CreateNoWindow = false;

            using (Process process = Process.Start(startInfo))
            {
                process.WaitForExit();
                if (process.ExitCode != 0)
                {
                    MessageBox.Show(
                        AppName + " installation failed. Exit code: " + process.ExitCode,
                        AppName + " Setup",
                        MessageBoxButtons.OK,
                        MessageBoxIcon.Error);
                    return process.ExitCode;
                }
            }

            MessageBox.Show(
                AppName + " installation completed.",
                AppName + " Setup",
                MessageBoxButtons.OK,
                MessageBoxIcon.Information);
            return 0;
        }
        catch (Exception ex)
        {
            MessageBox.Show(
                AppName + " installation failed.\n\n" + ex.Message,
                AppName + " Setup",
                MessageBoxButtons.OK,
                MessageBoxIcon.Error);
            return 1;
        }
        finally
        {
            try
            {
                if (Directory.Exists(tempDir))
                {
                    Directory.Delete(tempDir, true);
                }
            }
            catch
            {
            }
        }
    }

    private static void WriteResource(string resourceName, string destinationPath)
    {
        Assembly assembly = Assembly.GetExecutingAssembly();
        using (Stream input = assembly.GetManifestResourceStream(resourceName))
        {
            if (input == null)
            {
                throw new InvalidOperationException("Missing setup resource: " + resourceName);
            }

            using (FileStream output = new FileStream(destinationPath, FileMode.Create, FileAccess.Write))
            {
                input.CopyTo(output);
            }
        }
    }

    private static string Quote(string value)
    {
        return "\"" + value.Replace("\"", "\\\"") + "\"";
    }
}
'@ | Set-Content -LiteralPath $installerSourcePath -Encoding ASCII
}

function Invoke-InstallScriptSelfTest {
    $testInstallDir = Join-Path $tempRoot "install_test"
    Write-Host "설치 스크립트 자체 점검을 실행합니다."
    Invoke-Checked `
        -FilePath "powershell.exe" `
        -Arguments @(
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            $stagedInstallScriptPath,
            "-PayloadZip",
            $payloadZip,
            "-InstallDir",
            $testInstallDir,
            "-NoDesktopShortcut",
            "-NoStartMenuShortcut",
            "-NoRegistry",
            "-SkipDataDirs"
        )

    $testExe = Join-Path $testInstallDir "DentalArchive.exe"
    if (-not (Test-Path -LiteralPath $testExe)) {
        throw "설치 스크립트 자체 점검 실패: 테스트 설치 exe가 없습니다."
    }
}

function Invoke-SetupCompile {
    $compilerPath = Get-CSharpCompiler
    New-InstallerBootstrapperSource

    Write-Host "setup.exe 부트스트랩을 컴파일합니다."
    Invoke-Checked `
        -FilePath $compilerPath `
        -Arguments @(
            "/nologo",
            "/target:winexe",
            "/out:$setupPath",
            "/win32icon:$appIconPath",
            "/reference:System.dll",
            "/reference:System.Windows.Forms.dll",
            "/resource:$payloadZip,DentalArchiveApp.zip",
            "/resource:$stagedInstallScriptPath,install_dental_archive.ps1",
            $installerSourcePath
        )

    if (-not (Test-Path -LiteralPath $setupPath)) {
        throw "setup.exe 생성에 실패했습니다: $setupPath"
    }

    $setupItem = Get-Item -LiteralPath $setupPath
    if ($setupItem.Length -lt 5MB) {
        throw "setup.exe 크기가 비정상적으로 작습니다: $($setupItem.Length) bytes"
    }
}

try {
    Assert-InstallerPrerequisites
    Invoke-ExeBuildIfNeeded
    Assert-DistReady

    Remove-DirectoryIfExists -Path $tempRoot
    New-CleanPayload
    Invoke-InstallScriptSelfTest
    Invoke-SetupCompile

    Write-Host ""
    Write-Host "설치형 배포 파일 생성 완료"
    Write-Host "Setup: $setupPath"
}
finally {
    if (-not $KeepStaging) {
        Remove-DirectoryIfExists -Path $tempRoot -MaxAttempts 8 -Quiet
    }
    else {
        Write-Host "임시 빌드 폴더를 보존했습니다: $tempRoot"
    }
}
