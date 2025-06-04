@echo off
echo ===============================================================
echo  ULTRA SIMPLE COMMAND REGISTRATION
echo ===============================================================
echo.

cd /d "%~dp0"
cd novaops-discord

echo Running from directory: %CD%
echo.

echo Running the simplified registration script...
node run_register.js

echo.
echo ===============================================================
echo  DONE
echo ===============================================================
echo.
echo Now run RUN_BOT.bat to start the Discord bot.
echo.

cd ..
pause 