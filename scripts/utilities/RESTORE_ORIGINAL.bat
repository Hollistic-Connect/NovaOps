@echo off
SETLOCAL EnableDelayedExpansion

echo =============================================
echo  MYSTICONNECT AI - RESTORE ORIGINAL FILES
echo =============================================
echo.
echo This script will restore the original working files.
echo.
echo Press any key to continue...
pause > nul

:: Set working directory
cd /d "%~dp0"

:: Kill all running processes first
echo.
echo Stopping all running processes...
taskkill /F /FI "WINDOWTITLE eq *Discord Bot*" >nul 2>&1
taskkill /F /FI "WINDOWTITLE eq *WebSocket*" >nul 2>&1
taskkill /F /FI "WINDOWTITLE eq *Audio Server*" >nul 2>&1
taskkill /F /FI "IMAGENAME eq python.exe" /FI "WINDOWTITLE eq *MystiConnect*" >nul 2>&1
taskkill /F /FI "IMAGENAME eq node.exe" /FI "WINDOWTITLE eq *MystiConnect*" >nul 2>&1

:: Clear port 6789
echo.
echo Clearing port 6789...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :6789 ^| findstr LISTENING') do (
    echo Killing process with PID: %%a
    taskkill /F /PID %%a >nul 2>&1
)

echo.
echo Restoring original files...

:: Restore bot.py if we have the original backup
if exist "novaops-discord\bot.py.original" (
    echo - Restoring original bot.py file...
    copy /Y "novaops-discord\bot.py.original" "novaops-discord\bot.py" >nul
) else (
    echo - Original bot.py backup not found!
)

echo.
echo Restoration complete!
echo.
echo Now run the RUN_SIMPLE.bat script to start the bot.
echo.
echo Press any key to exit...
pause > nul

ENDLOCAL 