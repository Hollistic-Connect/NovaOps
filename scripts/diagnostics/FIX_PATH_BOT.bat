@echo off
SETLOCAL EnableDelayedExpansion

echo =============================================
echo  MYSTICONNECT AI - PATH FIXED BOT
echo =============================================
echo.

:: Store the full path to the workspace directory
set "WORKSPACE_DIR=%~dp0"
echo Full workspace path: %WORKSPACE_DIR%

:: Kill any processes using port 6789
echo.
echo Clearing port 6789...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :6789 ^| findstr LISTENING') do (
    echo Killing process with PID: %%a
    taskkill /F /PID %%a >nul 2>&1
)

:: Wait for processes to close
timeout /t 2 /nobreak > nul

:: Start the WebSocket server with full path
echo.
echo Starting WebSocket server...
start "WebSocket Server" cmd /c "cd /d "%WORKSPACE_DIR%novaops-discord" && node server.js"

:: Wait for server to start
timeout /t 3 /nobreak > nul

:: Start the Discord bot with full path in a new window
echo.
echo Starting Discord bot...
start "Discord Bot" cmd /c "cd /d "%WORKSPACE_DIR%novaops-discord" && py bot.py"

echo.
echo Both components should now be running in separate windows.
echo If you still have issues, try running these commands manually:
echo.
echo cd /d "%WORKSPACE_DIR%novaops-discord"
echo node server.js
echo.
echo cd /d "%WORKSPACE_DIR%novaops-discord"
echo py bot.py

ENDLOCAL
pause 