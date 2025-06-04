@echo off
echo ===============================================================
echo  MYSTICONNECT DISCORD BOT - VOICE FIX
echo ===============================================================
echo.

cd /d "%~dp0"
echo Working directory: %CD%
echo.

echo Installing voice packages directly...
pip install pvporcupine
pip install SpeechRecognition
pip install openai-whisper
pip install elevenlabs

echo.
echo Checking Python packages...
echo.
pip list | findstr pvporcupine
pip list | findstr speech
pip list | findstr whisper
pip list | findstr elevenlabs

echo.
echo ===============================================================
echo  VOICE PACKAGES INSTALLED
echo ===============================================================
echo.
echo You can now run START_BOT.bat to start the bot.
echo The bot should be able to recognize "Hey Nova" wake words.
echo.
pause 