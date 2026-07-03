@echo off
setlocal
cd /d "%~dp0"

powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0build_exe.ps1" %*

if errorlevel 1 (
    echo.
    echo Build failed. Press any key to close this window.
    pause >nul
    exit /b 1
)

echo.
echo Build completed. Press any key to close this window.
pause >nul
