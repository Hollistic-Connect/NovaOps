@echo off
echo ===============================================================
echo  INSTALLING WAKE WORD DETECTION PACKAGE
echo ===============================================================
echo.

cd /d "%~dp0"
echo Working directory: %CD%
echo.

echo Installing pvporcupine wake word detection package...
python -m pip install pvporcupine

echo.
echo ===============================================================
echo  WAKE WORD PACKAGE INSTALLED
echo ===============================================================
echo.
echo You can now run START_MYSTICONNECT.bat to start the bot.
echo.
pause 