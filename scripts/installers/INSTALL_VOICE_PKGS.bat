@echo off
echo ===============================================================
echo  MYSTICONNECT DISCORD BOT - VOICE RECOGNITION INSTALLER
echo ===============================================================
echo.

cd /d "%~dp0"
echo Working directory: %CD%
echo.

echo Checking for Python launcher...
py --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Python launcher not found.
    echo Please install Python from https://www.python.org/downloads/
    echo and make sure "Add py launcher" is checked during installation.
    goto :error
) else (
    echo [SUCCESS] Python launcher found.
)

echo.
echo Installing voice recognition packages...
py -m pip install --upgrade pip
py -m pip install pvporcupine
py -m pip install openai-whisper
py -m pip install elevenlabs
py -m pip install langchain langchain-openai

echo.
echo ===============================================================
echo  VOICE RECOGNITION PACKAGES INSTALLED SUCCESSFULLY
echo ===============================================================
echo.
echo You can now run the bot components:
echo 1. RUN_NODE_BOT.bat
echo 2. RUN_PYTHON_AUDIO.bat
echo 3. RUN_DISCORD_BOT.bat
echo.
echo Or run all at once with CORE_START_ALL.bat
echo.
goto :end

:error
echo.
echo ===============================================================
echo  ERROR: VOICE PACKAGE INSTALLATION FAILED
echo ===============================================================
echo.
exit /b 1

:end
pause 