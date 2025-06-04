@echo off
SETLOCAL EnableDelayedExpansion

echo =============================================
echo  MYSTICONNECT AI - PORT CLEANER
echo =============================================
echo.
echo This script will check for and kill any processes
echo that are using port 6789 (WebSocket port).
echo.
echo Press any key to begin...
pause > nul

echo.
echo Checking for processes using port 6789...
netstat -ano | findstr "6789" > temp_ports.txt

set /a COUNT=0
for /f "tokens=5" %%a in (temp_ports.txt) do (
    set /a COUNT+=1
    set PID=%%a
    echo Found process with PID: !PID!
    
    for /f "tokens=1" %%p in ('tasklist /fi "PID eq !PID!" ^| findstr /i "node python"') do (
        echo Process name: %%p
        echo Attempting to kill process !PID!...
        taskkill /F /PID !PID!
        
        if !errorlevel! EQU 0 (
            echo [SUCCESS] Process !PID! terminated
        ) else (
            echo [WARN] Failed to terminate process !PID!
            echo You may need to run this script as administrator
        )
    )
)

if !COUNT! EQU 0 (
    echo No processes found using port 6789.
)

if exist temp_ports.txt del temp_ports.txt

echo.
echo =============================================
echo Port cleaning complete.
echo.
echo Next steps:
echo 1. Run DIAGNOSE.bat to verify port is now available
echo 2. If port is available, run RUN_STABLE.bat
echo =============================================

ENDLOCAL 