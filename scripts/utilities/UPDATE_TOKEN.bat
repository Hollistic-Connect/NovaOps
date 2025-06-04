@echo off
SETLOCAL EnableDelayedExpansion

echo =============================================
echo  MYSTICONNECT AI - DISCORD TOKEN UPDATER
echo =============================================
echo.
echo This script will help you update your Discord bot token.
echo.

:: Set working directory to script location
cd /d "%~dp0"

set SETTINGS_FILE=novaops-discord\utils\settings.json

:: Check if settings file exists
if not exist "%SETTINGS_FILE%" (
    echo [ERROR] Could not find settings.json file.
    echo Expected path: %CD%\%SETTINGS_FILE%
    echo.
    echo Press any key to exit...
    pause > nul
    exit /b 1
)

:: Display current token (masked)
echo Current settings.json path: %CD%\%SETTINGS_FILE%
echo.
echo Please enter your Discord bot token below.
echo You can get this from the Discord Developer Portal:
echo https://discord.com/developers/applications
echo.
echo Token should look like: ABCDEFGhijklMNOPQrstuvwxyz.12345.ABCDEFGH-ijklmnopqrs-tuvwxy
echo.

:: Get token from user
set /p NEW_TOKEN="Enter your Discord bot token: "

:: Check if token was entered
if "!NEW_TOKEN!"=="" (
    echo.
    echo No token entered. Operation cancelled.
    echo.
    echo Press any key to exit...
    pause > nul
    exit /b 1
)

:: Create temp file
echo Creating backup of settings.json...
copy "%SETTINGS_FILE%" "%SETTINGS_FILE%.bak" >nul

:: Update token
echo.
echo Updating token in settings.json...

:: Read file line by line and replace token
type nul > temp_settings.json
for /f "tokens=*" %%a in ('type "%SETTINGS_FILE%"') do (
    set "line=%%a"
    set "newline=!line!"
    
    :: Find the token line using simple string match
    echo !line! | findstr /C:"token" >nul
    if !errorLevel! EQU 0 (
        echo !line! | findstr /C:"NOTION_TOKEN" >nul
        if !errorLevel! NEQ 0 (
            echo !line! | findstr /C:"discord" >nul
            if !errorLevel! EQU 0 (
                set "newline=    "token": "!NEW_TOKEN!","
            )
        )
    )
    
    echo !newline!>> temp_settings.json
)

:: Replace original file with new one
move /y temp_settings.json "%SETTINGS_FILE%" >nul

echo.
echo Token has been updated in settings.json!
echo A backup of the original file was saved as: %SETTINGS_FILE%.bak
echo.
echo You can now run SIMPLE_START.bat to start the system.
echo.
echo Press any key to exit...
pause > nul

ENDLOCAL 