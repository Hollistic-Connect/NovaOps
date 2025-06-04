@echo off
echo ===============================================================
echo  INSTALLING PORCUPINE WAKE WORD DETECTION
echo ===============================================================
echo.

cd /d "%~dp0"
echo Working directory: %CD%
echo.

echo Finding Python in common locations...

set PYTHON_PATHS=C:\Python311\python.exe;C:\Python39\python.exe;C:\Python38\python.exe;C:\Python37\python.exe;C:\Python310\python.exe;C:\Users\%USERNAME%\AppData\Local\Programs\Python\Python311\python.exe;C:\Users\%USERNAME%\AppData\Local\Programs\Python\Python310\python.exe;C:\Users\%USERNAME%\AppData\Local\Programs\Python\Python39\python.exe;C:\Users\%USERNAME%\AppData\Local\Programs\Python\Python38\python.exe;C:\Program Files\Python311\python.exe;C:\Program Files\Python39\python.exe;C:\Program Files\Python38\python.exe

for %%p in (%PYTHON_PATHS%) do (
    if exist %%p (
        echo Found Python: %%p
        echo Installing pvporcupine with found Python...
        "%%p" -m pip install pvporcupine
        "%%p" -m pip install SpeechRecognition
        goto :done
    )
)

echo Python not found in common locations.
echo Trying py launcher...

py -m pip install pvporcupine
py -m pip install SpeechRecognition

:done
echo.
echo ===============================================================
echo  INSTALLATION ATTEMPTED - CHECK FOR ERRORS ABOVE
echo ===============================================================
echo.
echo If you see successful installation messages above, you can 
echo now run START_BOT.bat to start the bot.
echo.
echo If you see errors, you may need to install Python or
echo fix your Python environment.
echo.
pause 