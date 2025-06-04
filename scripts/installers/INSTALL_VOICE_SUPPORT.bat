@echo off
echo ===============================================================
echo  INSTALLING VOICE SUPPORT PACKAGES (PyNaCl)
echo ===============================================================
echo.

cd /d "%~dp0"
echo Working directory: %CD%
echo.

echo Installing PyNaCl for Discord voice support...
python -m pip install PyNaCl

echo.
echo Installing pvporcupine wake word package...
python -m pip install pvporcupine

echo.
echo ===============================================================
echo  VOICE PACKAGES INSTALLED
echo ===============================================================
echo.
echo You can now run START_BOT.bat to start the bot.
echo.
pause 