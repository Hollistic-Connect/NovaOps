@echo off
echo ===============================================================
echo  MYSTICONNECT DISCORD BOT - NODE.JS COMPONENT (POWERSHELL)
echo ===============================================================
echo.

cd /d "%~dp0"
echo Working directory: %CD%
echo.

echo Creating required directories...
mkdir "novaops-discord\logs" 2>nul
mkdir "novaops-discord\temp" 2>nul
mkdir "novaops-discord\temp\audio" 2>nul
echo.

echo Starting Node.js audio bot...
cd novaops-discord
powershell -Command "Start-Process cmd -ArgumentList '/c','node','node_audio_bot.js'"
cd ..

echo.
echo Node.js component started in a new window.
echo.
pause 