@echo off
echo ===============================================================
echo  MYSTICONNECT DISCORD BOT - PYTHON AUDIO SERVER (POWERSHELL)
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

echo Starting Python audio server...
cd novaops-discord
powershell -Command "Start-Process cmd -ArgumentList '/c','python','listener/audio_server.py'"
cd ..

echo.
echo Python audio server started in a new window.
echo.
pause 