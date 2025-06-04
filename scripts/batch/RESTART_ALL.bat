@echo off
SETLOCAL EnableDelayedExpansion

echo =============================================
echo  MYSTICONNECT AI - RESTART ALL COMPONENTS
echo =============================================
echo.
echo This script will stop and restart all components.
echo.
echo Press any key to begin...
pause > nul

:: Set working directory
cd /d "%~dp0"

:: Step 1: Kill all existing processes
echo.
echo Step 1: Stopping all running components...

:: Kill Discord Bot and Python processes
echo - Stopping Python processes...
taskkill /F /FI "WINDOWTITLE eq Discord Bot*" >nul 2>&1
taskkill /F /FI "WINDOWTITLE eq Audio Server*" >nul 2>&1
taskkill /F /FI "IMAGENAME eq python.exe" /FI "WINDOWTITLE eq *MystiConnect*" >nul 2>&1

:: Kill Node.js processes
echo - Stopping Node.js processes...
taskkill /F /FI "WINDOWTITLE eq WebSocket Server*" >nul 2>&1
taskkill /F /FI "IMAGENAME eq node.exe" /FI "WINDOWTITLE eq *MystiConnect*" >nul 2>&1

:: Clear port 6789
echo - Clearing port 6789...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :6789 ^| findstr LISTENING') do (
    echo   Killing process with PID: %%a
    taskkill /F /PID %%a >nul 2>&1
)

:: Wait to ensure everything is shut down
timeout /t 3 /nobreak > nul

:: Step 2: Clear logs directory
echo.
echo Step 2: Clearing log files...
if exist "logs" (
    del /F /Q logs\*.log >nul 2>&1
) else (
    mkdir logs
)

:: Step 3: Create necessary directories
echo.
echo Step 3: Setting up directories...
if not exist "temp\audio" mkdir temp\audio 2>nul

:: Step 4: Restart components
echo.
echo Step 4: Starting components...

:: Find Python path
set PYTHON_PATH=python
where python >nul 2>&1
if %errorLevel% NEQ 0 (
    echo [ERROR] Python not found in PATH
    echo Please install Python 3.8+ and add it to your PATH
    echo Press any key to exit...
    pause > nul
    exit /b 1
)

:: Start WebSocket Server
echo - Starting WebSocket Server...
start "WebSocket Server - MystiConnect" cmd /c "cd novaops-discord && node server.js > ..\logs\websocket.log 2>&1"

:: Wait for server to start
timeout /t 5 /nobreak > nul

:: Start Audio Server
echo - Starting Audio Server...
start "Audio Server - MystiConnect" cmd /c "%PYTHON_PATH% novaops-discord\listener\audio_server.py > logs\audio_server.log 2>&1"

:: Wait for audio server to start
timeout /t 5 /nobreak > nul

:: Start Discord Bot
echo - Starting Discord Bot...
start "Discord Bot - MystiConnect" cmd /c "%PYTHON_PATH% novaops-discord\bot.py > logs\discord_debug.log 2>&1"

echo.
echo =============================================
echo All components have been restarted!
echo.
echo If you still experience issues with voice commands:
echo 1. Check the logs folder for error messages
echo 2. Try reinstalling dependencies with INSTALL_CORE_DEPS.bat
echo 3. Ensure you have a valid Discord token
echo.
echo For voice commands to work:
echo 1. Use /join to have the bot join your voice channel
echo 2. Speak clearly and say "Hey Nova" to get the bot's attention
echo 3. Or use /wake [command] to simulate a voice command
echo =============================================

ENDLOCAL 