@echo off
echo ===============================================================
echo  MYSTICONNECT DISCORD BOT - FORCE COMMAND REGISTRATION
echo ===============================================================
echo.

cd /d "%~dp0"
echo Working directory: %CD%
echo.

echo Stopping any existing Node.js processes...
taskkill /F /FI "WINDOWTITLE eq *NOVAOPS NODE*" >nul 2>&1

echo Running Node.js bot with force command register flag...
cd novaops-discord
start "NOVAOPS NODE" cmd /k node node_audio_bot.js --force-command-register
cd ..

echo.
echo ===============================================================
echo  COMMAND REGISTRATION STARTED
echo ===============================================================
echo.
echo The bot will register commands with Discord.
echo This process takes a few seconds to complete.
echo.
echo After registration completes, restart the bot normally with:
echo  - RUN_NODE_BOT.bat
echo  - RUN_PYTHON_AUDIO.bat 
echo  - RUN_DISCORD_BOT.bat
echo.
pause 