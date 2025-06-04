@echo off
echo ===============================================================
echo  MYSTICONNECT DISCORD BOT - MAIN BOT (POWERSHELL)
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

echo Starting main Discord bot...
cd novaops-discord
powershell -Command "Start-Process cmd -ArgumentList '/c','python','bot.py'"
cd ..

echo.
echo Main Discord bot started in a new window.
echo.
pause 