@echo off
echo ===============================================================
echo  MYSTICONNECT DISCORD BOT - LAUNCHER
echo ===============================================================
echo.

echo Starting MystiConnect AI with PowerShell script...
echo.

powershell -ExecutionPolicy Bypass -File "%~dp0CORE_START_ALL.ps1"

echo.
echo If PowerShell did not start, please run CORE_START_ALL.ps1 directly.
echo.

pause 