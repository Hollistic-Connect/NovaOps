@echo off
SETLOCAL EnableDelayedExpansion

echo =============================================
echo  MYSTICONNECT AI - DIAGNOSTIC TOOL
echo =============================================
echo.
echo This script will check for common issues that might
echo be causing problems with your MystiConnect AI setup.
echo.
echo Press any key to begin diagnostics...
pause > nul

:: Set full paths to avoid any path issues
set WORKSPACE_DIR=%~dp0
cd %WORKSPACE_DIR%

echo.
echo SYSTEM CHECKS:
echo ---------------------------------------------

:: Check if running as administrator
echo Checking for admin privileges...
net session >nul 2>&1
if %errorLevel% == 0 (
    echo [PASS] Running with administrator privileges
) else (
    echo [WARN] Not running as administrator - some features may not work
)

:: Find Python path and set it
echo Locating Python installation...
for /f "tokens=*" %%p in ('where python') do (
    set PYTHON_PATH=%%p
    goto :found_python
)
:found_python

:: Check Python installation
echo Checking Python installation...
if defined PYTHON_PATH (
    "%PYTHON_PATH%" --version >nul 2>&1
    if %errorLevel% == 0 (
        for /f "tokens=*" %%i in ('"%PYTHON_PATH%" --version') do set PYTHON_VERSION=%%i
        echo [PASS] Python is installed (Version: !PYTHON_VERSION!)
    ) else (
        echo [FAIL] Python is not functioning correctly
        echo       Please reinstall Python from https://python.org/
    )
) else (
    echo [FAIL] Python is not installed or not in PATH
    echo       Please install Python from https://python.org/
)

:: Check Node.js installation
echo Checking Node.js installation...
node --version >nul 2>&1
if %errorLevel% == 0 (
    for /f "tokens=*" %%i in ('node --version') do set NODE_VERSION=%%i
    echo [PASS] Node.js is installed (Version: !NODE_VERSION!)
) else (
    echo [FAIL] Node.js is not installed or not in PATH
    echo       Please install Node.js from https://nodejs.org/
)

:: Check necessary directories
echo Checking directory structure...
if exist "novaops-discord" (
    echo [PASS] novaops-discord directory exists
) else (
    echo [FAIL] novaops-discord directory not found
    echo       Run FIX_STRUCTURE.bat to create the required directories
)

if exist "novaops-discord\utils\settings.json" (
    echo [PASS] Settings file exists
) else (
    echo [FAIL] Settings file not found
    echo       Run FIX_STRUCTURE.bat to create a default settings file
)

if exist "novaops-discord\listener\audio_server.py" (
    echo [PASS] Audio server exists
) else (
    echo [FAIL] Audio server not found
    echo       Copy audio_server.py to novaops-discord\listener\ directory
)

:: Find pip path
set PIP_PATH=
if defined PYTHON_PATH (
    set PIP_PATH="%PYTHON_PATH%" -m pip
)

:: Check required dependencies
echo.
echo DEPENDENCY CHECKS:
echo ---------------------------------------------

if defined PIP_PATH (
    echo Checking WebSocket packages...
    %PIP_PATH% list | findstr "websockets" >nul 2>&1
    if %errorLevel% == 0 (
        echo [PASS] Python websockets package is installed
    ) else (
        echo [FAIL] Python websockets package not found
        echo       Try running: INSTALL_CORE_DEPS.bat
    )

    echo Checking Discord packages...
    %PIP_PATH% list | findstr "nextcord" >nul 2>&1
    if %errorLevel% == 0 (
        echo [PASS] Python nextcord package is installed
    ) else (
        echo [FAIL] Python nextcord package not found
        echo       Try running: INSTALL_CORE_DEPS.bat
    )
) else (
    echo [FAIL] Cannot check Python packages - pip not found
    echo       Fix Python installation first
)

echo Checking Node.js packages...
cd novaops-discord 2>nul
if %errorLevel% == 0 (
    if exist "node_modules\discord.js" (
        echo [PASS] Node.js discord.js package is installed locally
    ) else (
        echo [WARN] Node.js discord.js package not found locally
        echo       Try running: INSTALL_CORE_DEPS.bat
    )
    
    if exist "node_modules\ws" (
        echo [PASS] Node.js ws package is installed locally
    ) else (
        echo [WARN] Node.js ws package not found locally
        echo       Try running: INSTALL_CORE_DEPS.bat
    )
    
    cd %WORKSPACE_DIR%
) else (
    echo [WARN] Could not check Node.js packages - directory not found
)

:: Check port availability
echo.
echo PORT CHECKS:
echo ---------------------------------------------

echo Checking WebSocket port (6789)...
netstat -ano | findstr "6789" >nul
if %errorLevel% == 0 (
    echo [WARN] Port 6789 is already in use, might cause conflicts
    echo       Run CLEAR_PORTS.bat before starting the system
) else (
    echo [PASS] Port 6789 is available
)

:: Check settings file
echo.
echo SETTINGS CHECKS:
echo ---------------------------------------------

if exist "novaops-discord\utils\settings.json" (
    echo Checking Discord token...
    type "novaops-discord\utils\settings.json" | findstr "YOUR_DISCORD_TOKEN_HERE" >nul
    if %errorLevel% == 0 (
        echo [FAIL] Discord token is not configured in settings.json
        echo       Please replace "YOUR_DISCORD_TOKEN_HERE" with your actual token
    ) else (
        echo [PASS] Discord token appears to be configured
    )
) else (
    echo [FAIL] Cannot check settings - file not found
)

echo.
echo =============================================
echo Diagnostic checks complete.
echo.
echo Next steps:
echo 1. If you see [FAIL] messages, run FIX_STRUCTURE.bat first
echo 2. Then run INSTALL_CORE_DEPS.bat to install dependencies
echo 3. If everything looks good, run RUN_STABLE.bat
echo.
echo If you still have problems, try:
echo - Running as administrator
echo - Disabling antivirus temporarily
echo - Checking firewall settings
echo =============================================

ENDLOCAL 