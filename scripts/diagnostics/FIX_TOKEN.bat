@echo off
SETLOCAL EnableDelayedExpansion

echo =============================================
echo  MYSTICONNECT AI - FIX DISCORD TOKEN
echo =============================================
echo.
echo This script will help you update your Discord bot token.
echo.
echo Your current token is:
type "novaops-discord\utils\settings.json" | findstr "token"
echo.

set /p TOKEN="Enter your Discord bot token: "

if "%TOKEN%"=="" (
    echo No token entered, exiting without changes.
    goto :EOF
)

echo.
echo Updating token in settings.json...

:: Create a backup of the settings file
copy "novaops-discord\utils\settings.json" "novaops-discord\utils\settings.json.bak" > nul

:: Use PowerShell to update the token in the JSON file
powershell -Command "(Get-Content 'novaops-discord\utils\settings.json') -replace '\"token\": \"[^\"]*\"', '\"token\": \"%TOKEN%\"' | Set-Content 'novaops-discord\utils\settings.json'"

echo.
echo Token updated. A backup of your settings was saved to settings.json.bak
echo.
echo You can now run RUN_BASIC_BOT.bat to start the bot with the new token.

ENDLOCAL
pause 