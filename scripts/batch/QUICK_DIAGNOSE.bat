@echo off
SETLOCAL EnableDelayedExpansion

echo =============================================
echo  MYSTICONNECT AI - QUICK DIAGNOSTICS
echo =============================================
echo.
echo Performing basic system checks...
echo.

:: Set working directory to script location
cd /d "%~dp0"
echo Working directory: %CD%

:: Check if required directories exist
echo.
echo Checking required directories...
if exist "novaops-discord" (
    echo - novaops-discord: FOUND
) else (
    echo - novaops-discord: MISSING (critical error)
)

if exist "novaops-discord\utils" (
    echo - novaops-discord\utils: FOUND
) else (
    echo - novaops-discord\utils: MISSING (critical error)
)

if exist "novaops-discord\listener" (
    echo - novaops-discord\listener: FOUND
) else (
    echo - novaops-discord\listener: MISSING (critical error)
)

:: Create log and temp directories if they don't exist
if not exist "logs" mkdir logs
if not exist "temp\audio" mkdir temp\audio 2>nul

:: Check Python
echo.
echo Checking Python installation...
where python >nul 2>&1
if %errorLevel% EQU 0 (
    for /f "tokens=*" %%i in ('python --version 2^>^&1') do (
        echo - Python: FOUND (%%i)
    )
) else (
    echo - Python: MISSING (critical error)
    echo   Please install Python 3.8 or newer
)

:: Check Node.js
echo.
echo Checking Node.js installation...
where node >nul 2>&1
if %errorLevel% EQU 0 (
    for /f "tokens=*" %%i in ('node --version 2^>^&1') do (
        echo - Node.js: FOUND (%%i)
    )
) else (
    echo - Node.js: MISSING (critical error)
    echo   Please install Node.js 14 or newer
)

:: Check settings.json
echo.
echo Checking Discord settings...
if exist "novaops-discord\utils\settings.json" (
    echo - settings.json: FOUND
    
    :: Check token format
    findstr /C:"TOKEN_GOES_HERE" "novaops-discord\utils\settings.json" >nul
    if !errorLevel! EQU 0 (
        echo - Discord token: DEFAULT PLACEHOLDER (needs to be updated)
        echo   Please run UPDATE_TOKEN.bat to set your Discord token
    ) else (
        echo - Discord token: CUSTOM (format not verified)
    )
) else (
    echo - settings.json: MISSING (critical error)
    echo   Please check novaops-discord\utils folder
)

:: Check if port 6789 is available
echo.
echo Checking port availability...
netstat -ano | findstr :6789 | findstr LISTENING >nul
if %errorLevel% EQU 0 (
    echo - Port 6789: IN USE (conflict detected)
    echo   This port is needed by the WebSocket server
) else (
    echo - Port 6789: AVAILABLE
)

:: Summary
echo.
echo =============================================
echo DIAGNOSIS SUMMARY
echo =============================================
echo.
echo If any "critical error" was found above, you need to
echo fix it before the system will work properly.
echo.
echo Recommended steps:
echo 1. Make sure Python and Node.js are installed
echo 2. Run UPDATE_TOKEN.bat to set your Discord token
echo 3. Run SIMPLE_START.bat to start the system
echo.
echo Press any key to exit...
pause > nul

ENDLOCAL 