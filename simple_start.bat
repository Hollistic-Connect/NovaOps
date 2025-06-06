@echo off
SETLOCAL EnableDelayedExpansion

echo =============================================
echo  MYSTICONNECT AI - SIMPLE STARTUP
echo =============================================
echo.
echo This is a simplified startup script with fewer dependencies.
echo.
echo Press any key to start...
pause > nul

:: Set working directory to script location
cd /d "%~dp0"
echo Current directory: %CD%

:: Create necessary directories
if not exist "logs" mkdir logs
if not exist "temp\audio" mkdir temp\audio

:: Clear any processes using port 6789
echo.
echo Checking for processes using port 6789...
netstat -ano | findstr :6789 | findstr LISTENING > nul
if %errorLevel% EQU 0 (
    echo Port 6789 is in use. Attempting to clear...
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr :6789 ^| findstr LISTENING') do (
        echo Killing process with PID: %%a
        taskkill /F /PID %%a >nul 2>&1
    )
    timeout /t 2 /nobreak > nul
)

:: Find Python path
echo.
echo Locating Python...
set PYTHON_PATH=python
where python >nul 2>&1
if %errorLevel% NEQ 0 (
    echo [ERROR] Python not found in PATH
    echo Please install Python 3.8+ and add it to your PATH
    echo Press any key to exit...
    pause > nul
    exit /b 1
)

:: Start components one by one

:: 1. Start WebSocket Server
echo.
echo [Step 1/3] Starting WebSocket Server...
start "WebSocket Server" cmd /c "cd novaops-discord && node server.js > ..\logs\websocket.log 2>&1"

:: Wait for WebSocket server to initialize
echo Waiting for WebSocket server to initialize...
timeout /t 5 /nobreak > nul

:: 2. Start Audio Server
echo.
echo [Step 2/3] Starting Audio Server...
start "Audio Server" cmd /c "cd /d %CD% && %PYTHON_PATH% novaops-discord\listener\audio_server.py > logs\audio_server.log 2>&1"

:: Wait for Audio server to initialize
echo Waiting for Audio server to initialize...
timeout /t 5 /nobreak > nul

:: 3. Start Discord Bot
echo.
echo [Step 3/3] Starting Discord Bot...
start "Discord Bot" cmd /c "cd /d %CD% && %PYTHON_PATH% novaops-discord\bot.py > logs\discord_debug.log 2>&1"

echo.
echo =============================================
echo All components started!
echo.
echo If you need to stop the system, simply close all
echo three command windows that were opened.
echo.
echo Check the log files in the logs directory if
echo you encounter any issues:
echo - logs\websocket.log
echo - logs\audio_server.log
echo - logs\discord_debug.log
echo =============================================

echo.
echo Press any key to exit this window...
pause > nul

ENDLOCAL