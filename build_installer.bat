@echo off
setlocal
cd /d "%~dp0"

powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0build_installer.ps1" %*

if errorlevel 1 (
    echo.
    echo Installer build failed. Press any key to close this window.
    pause >nul
    exit /b 1
)

echo.
echo Installer build completed. Press any key to close this window.
pause >nul
