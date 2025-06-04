@echo off
SETLOCAL EnableDelayedExpansion

echo =============================================
echo  MYSTICONNECT AI - CORE DEPENDENCIES INSTALLER
echo =============================================
echo.
echo This script will install just the essential dependencies
echo needed for the core functionality of MystiConnect AI.
echo.
echo Press any key to begin installation...
pause > nul

:: Set full paths to avoid any path issues
set WORKSPACE_DIR=%~dp0
cd %WORKSPACE_DIR%

:: Try to locate Python more reliably
echo Searching for Python installation...
set PYTHON_PATH=

:: Try different methods to find Python
where python >nul 2>&1
if %errorLevel% EQU 0 (
    for /f "tokens=*" %%p in ('where python') do (
        set PYTHON_PATH=%%p
        echo Found Python at: !PYTHON_PATH!
        goto python_found
    )
)

:: Check common installation paths if 'where' failed
echo Python not found in PATH, checking common locations...
set PYTHON_LOCATIONS=^
C:\Python39\python.exe^
C:\Python38\python.exe^
C:\Python310\python.exe^
C:\Python311\python.exe^
C:\Python312\python.exe^
C:\Python313\python.exe^
C:\Users\%USERNAME%\AppData\Local\Programs\Python\Python39\python.exe^
C:\Users\%USERNAME%\AppData\Local\Programs\Python\Python38\python.exe^
C:\Users\%USERNAME%\AppData\Local\Programs\Python\Python310\python.exe^
C:\Users\%USERNAME%\AppData\Local\Programs\Python\Python311\python.exe^
C:\Users\%USERNAME%\AppData\Local\Programs\Python\Python312\python.exe^
C:\Users\%USERNAME%\AppData\Local\Programs\Python\Python313\python.exe

for %%p in (%PYTHON_LOCATIONS%) do (
    if exist "%%p" (
        set PYTHON_PATH="%%p"
        echo Found Python at: !PYTHON_PATH!
        goto python_found
    )
)

echo [ERROR] Python executable not found
echo Please install Python 3.8+ from https://python.org/
echo Press any key to exit...
pause > nul
exit /b 1

:python_found
:: Check Python installation
echo.
echo Checking Python installation...
%PYTHON_PATH% --version >nul 2>&1
if %errorLevel% EQU 0 (
    for /f "tokens=*" %%i in ('%PYTHON_PATH% --version') do set PYTHON_VERSION=%%i
    echo [OK] Python is installed (Version: !PYTHON_VERSION!)
) else (
    echo [ERROR] Python installation found but not working correctly
    echo Please reinstall Python 3.8+ from https://python.org/
    echo Press any key to exit...
    pause > nul
    exit /b 1
)

:: Check Node.js installation
echo Checking Node.js installation...
node --version >nul 2>&1
if %errorLevel% EQU 0 (
    for /f "tokens=*" %%i in ('node --version') do set NODE_VERSION=%%i
    echo [OK] Node.js is installed (Version: !NODE_VERSION!)
) else (
    echo [ERROR] Node.js is not installed or not in PATH
    echo Please install Node.js from https://nodejs.org/
    echo Press any key to exit...
    pause > nul
    exit /b 1
)

:: Create essential directories if they don't exist
if not exist "novaops-discord" (
    echo [ERROR] novaops-discord directory doesn't exist
    echo Please run FIX_STRUCTURE.bat first
    echo Press any key to exit...
    pause > nul
    exit /b 1
)

:: Install Python dependencies
echo.
echo Installing core Python dependencies...
%PYTHON_PATH% -m pip install --upgrade pip
echo Installed pip, now installing required packages...
%PYTHON_PATH% -m pip install nextcord websockets numpy wavio SpeechRecognition gtts
if %errorLevel% NEQ 0 (
    echo [ERROR] Failed to install Python dependencies
    echo Trying alternative method...
    %PYTHON_PATH% -m ensurepip --upgrade
    %PYTHON_PATH% -m pip install --user nextcord websockets numpy wavio SpeechRecognition gtts
    if %errorLevel% NEQ 0 (
        echo [ERROR] Both methods failed to install Python dependencies
        echo Try running the script as administrator
        echo Press any key to exit...
        pause > nul
        exit /b 1
    )
)

:: Create __init__.py files for modules if they don't exist
if not exist "novaops-discord\modules\__init__.py" (
    echo Creating modules/__init__.py...
    (
        echo # Make modules directory a package
    ) > novaops-discord\modules\__init__.py
)

if not exist "novaops-discord\utils\__init__.py" (
    echo Creating utils/__init__.py...
    (
        echo # Make utils directory a package
    ) > novaops-discord\utils\__init__.py
)

:: Install Node.js dependencies
echo.
echo Installing core Node.js dependencies...
cd novaops-discord
npm install discord.js @discordjs/voice ws prism-media
if %errorLevel% NEQ 0 (
    echo [ERROR] Failed to install Node.js dependencies
    echo Try running the script as administrator
    echo Press any key to exit...
    pause > nul
    exit /b 1
)

echo.
echo =============================================
echo Core dependencies installed successfully!
echo.
echo Now you can run RUN_STABLE.bat to start the system.
echo =============================================

ENDLOCAL 