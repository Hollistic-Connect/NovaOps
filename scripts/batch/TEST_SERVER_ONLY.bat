@echo off
SETLOCAL EnableDelayedExpansion

echo =============================================
echo  MYSTICONNECT AI - WEBSOCKET SERVER TEST
echo =============================================
echo.
echo This script will start only the WebSocket server
echo for isolated testing without other components.
echo.
echo Press any key to start the server...
pause > nul

:: Set working directory
cd /d "%~dp0"

:: Create logs directory if it doesn't exist
if not exist "logs" mkdir logs

:: Clear any processes using port 6789
echo Checking if port 6789 is in use...
netstat -ano | findstr :6789 | findstr LISTENING > temp_ports.txt
set /p PORTS=<temp_ports.txt
if not "!PORTS!"=="" (
    echo Port 6789 is in use. Attempting to clear...
    for /f "tokens=5" %%a in (temp_ports.txt) do (
        echo Killing process with PID: %%a
        taskkill /F /PID %%a >nul 2>&1
    )
    
    :: Wait to ensure port is released
    timeout /t 2 /nobreak > nul
    
    :: Verify port is now available
    netstat -ano | findstr :6789 | findstr LISTENING > temp_ports.txt
    set /p PORTS=<temp_ports.txt
    if not "!PORTS!"=="" (
        echo [ERROR] Failed to clear port 6789, it's still in use.
        echo Try running CLEAR_PORTS.bat first or restart your computer.
        echo Press any key to exit...
        pause > nul
        exit /b 1
    )
)

:: Start the WebSocket server
echo.
echo Starting WebSocket Server on port 6789...

:: Use test_server.js for simpler testing
echo Using test_server.js which runs on port 6790
echo This avoids conflicts with the main server
node test_server.js

:: If node server exits
echo.
echo WebSocket server has stopped.
echo.
echo If the server failed to start, check for these issues:
echo 1. Make sure Node.js is installed properly
echo 2. Verify that the ws module is installed (npm install ws)
echo 3. Check if your firewall is blocking the connection
echo.
echo Press any key to exit...
pause > nul

:: Clean up temporary files
if exist temp_ports.txt del temp_ports.txt

ENDLOCAL 