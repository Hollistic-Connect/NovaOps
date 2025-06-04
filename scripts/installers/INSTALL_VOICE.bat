@echo off
echo ===============================================================
echo  MYSTICONNECT DISCORD BOT - VOICE PACKAGE INSTALLER
echo ===============================================================
echo.

cd /d "%~dp0"
echo Working directory: %CD%
echo.

echo Installing voice packages...
python -m pip install pvporcupine
python -m pip install openai-whisper

echo.
echo ===============================================================
echo  VOICE PACKAGES INSTALLED
echo ===============================================================
echo.
echo You can now run RUN_BOT.bat to start the bot.
echo.
pause 