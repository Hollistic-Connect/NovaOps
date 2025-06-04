@echo off
SETLOCAL EnableDelayedExpansion

echo =============================================
echo  MYSTICONNECT AI - RESET BOT FILES
echo =============================================
echo.
echo This script will reset the bot to its original working state.
echo.
echo Press any key to continue...
pause > nul

:: Set working directory
cd /d "%~dp0"

:: Kill all running processes
echo.
echo Stopping all running processes...
taskkill /F /FI "WINDOWTITLE eq *Discord Bot*" >nul 2>&1
taskkill /F /FI "WINDOWTITLE eq *WebSocket*" >nul 2>&1
taskkill /F /FI "WINDOWTITLE eq *Audio Server*" >nul 2>&1
taskkill /F /FI "IMAGENAME eq python.exe" /FI "WINDOWTITLE eq *MystiConnect*" >nul 2>&1
taskkill /F /FI "IMAGENAME eq node.exe" /FI "WINDOWTITLE eq *MystiConnect*" >nul 2>&1

:: Check if backup files exist and restore them
echo.
echo Checking for backup files...

if exist "novaops-discord\bot.py.bak" (
    echo Restoring original bot.py file...
    copy /Y "novaops-discord\bot.py.bak" "novaops-discord\bot.py" >nul
) else (
    echo Creating backup of current bot.py...
    copy "novaops-discord\bot.py" "novaops-discord\bot.py.bak" >nul
)

if exist "novaops-discord\server.js.bak" (
    echo Restoring original server.js file...
    copy /Y "novaops-discord\server.js.bak" "novaops-discord\server.js" >nul
) else (
    echo Creating backup of current server.js...
    copy "novaops-discord\server.js" "novaops-discord\server.js.bak" >nul
)

if exist "novaops-discord\listener\audio_server.py.bak" (
    echo Restoring original audio_server.py file...
    copy /Y "novaops-discord\listener\audio_server.py.bak" "novaops-discord\listener\audio_server.py" >nul
)

:: Make sure the settings.json file has the right token
echo.
echo Ensuring Discord token is set correctly...
type "novaops-discord\utils\settings.json" | findstr /C:"TOKEN_GOES_HERE" >nul
if %errorLevel% EQU 0 (
    echo WARNING: Discord token appears to be a placeholder.
    echo Please update your token in novaops-discord\utils\settings.json
)

echo.
echo Reset complete!
echo.
echo To start the bot in its original state, run RUN_SIMPLE.bat
echo.
echo Press any key to exit...
pause > nul

ENDLOCAL 