@echo off
echo ===============================================================
echo  MYSTICONNECT BOT - PYTHON ENVIRONMENT FIX
echo ===============================================================
echo.

cd /d "%~dp0"
echo Working directory: %CD%
echo.

REM Check if Python is installed
echo Checking for Python...
python --version 2>nul
if %ERRORLEVEL% neq 0 (
    echo ERROR: Python is not installed or not in PATH.
    echo.
    echo Please install Python from https://www.python.org/downloads/
    echo Be sure to check "Add Python to PATH" during installation.
    echo.
    echo After installing Python, run this script again.
    goto :error
) else (
    echo Python found.
)

REM Check if pip is installed
echo Checking for pip...
python -m pip --version 2>nul
if %ERRORLEVEL% neq 0 (
    echo Installing pip...
    python -m ensurepip --upgrade
) else (
    echo pip found.
)

REM Install required packages
echo Installing required Python packages...
python -m pip install nextcord
python -m pip install SpeechRecognition
python -m pip install websockets
python -m pip install numpy
python -m pip install wavio
python -m pip install gTTS
python -m pip install PyNaCl

echo.
echo ===============================================================
echo  PYTHON ENVIRONMENT FIXED SUCCESSFULLY
echo ===============================================================
echo.
echo You can now run SIMPLE_START.bat to start your Discord bot!
echo.
goto :end

:error
echo.
echo ===============================================================
echo  ERROR: PYTHON FIX FAILED
echo ===============================================================
echo.
echo Please install Python manually and try again.
echo.
exit /b 1

:end 