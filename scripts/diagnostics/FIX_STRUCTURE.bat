@echo off
SETLOCAL EnableDelayedExpansion

echo =============================================
echo  MYSTICONNECT AI - DIRECTORY STRUCTURE FIXER
echo =============================================
echo.
echo This script will fix the directory structure for your MystiConnect AI setup.
echo.
echo Press any key to begin...
pause > nul

:: Get the current directory
set CURRENT_DIR=%~dp0
cd %CURRENT_DIR%

echo.
echo Current directory: %CURRENT_DIR%
echo.

:: Check if novaops-discord directory exists at the root level
if not exist "novaops-discord" (
    echo Creating novaops-discord directory...
    mkdir novaops-discord
)

:: Create subdirectories if they don't exist
if not exist "novaops-discord\utils" (
    echo Creating utils directory...
    mkdir novaops-discord\utils
)

if not exist "novaops-discord\listener" (
    echo Creating listener directory...
    mkdir novaops-discord\listener
)

if not exist "novaops-discord\modules" (
    echo Creating modules directory...
    mkdir novaops-discord\modules
)

if not exist "temp" (
    echo Creating temp directory...
    mkdir temp
)

if not exist "temp\audio" (
    echo Creating temp\audio directory...
    mkdir temp\audio
)

if not exist "logs" (
    echo Creating logs directory...
    mkdir logs
)

:: Check if we need to move files
echo.
echo Checking if files need to be moved...

:: Move files if they exist at the wrong level
if exist "*.py" (
    echo Moving Python files to appropriate directories...
    :: Check for audio server
    if exist "audio_server.py" (
        echo Moving audio_server.py to listener directory...
        move "audio_server.py" "novaops-discord\listener\"
    )
    
    :: Check for bot file
    if exist "bot.py" (
        echo Moving bot.py to novaops-discord directory...
        move "bot.py" "novaops-discord\"
    )
    
    :: Check for test websocket file
    if exist "test_websocket.py" (
        echo Moving test_websocket.py to novaops-discord directory...
        move "test_websocket.py" "novaops-discord\"
    )
)

:: Move JavaScript files if needed
if exist "*.js" (
    echo Moving JavaScript files to novaops-discord directory...
    for %%f in (*.js) do (
        echo Moving %%f...
        move "%%f" "novaops-discord\"
    )
)

:: Create a basic settings.json if it doesn't exist
if not exist "novaops-discord\utils\settings.json" (
    echo Creating default settings.json file...
    (
        echo {
        echo   "discord": {
        echo     "token": "YOUR_DISCORD_TOKEN_HERE",
        echo     "prefix": "!",
        echo     "admin_roles": ["Admin", "Core Team"],
        echo     "authorized_channels": ["core-team", "meeting-logs", "alerts", "campaign-content"],
        echo     "voice_channels": ["team-voice", "meeting-room"]
        echo   },
        echo   "websocket": {
        echo     "port": 6789,
        echo     "host": "localhost"
        echo   },
        echo   "voice": {
        echo     "wake_words": ["hey nova", "nova", "hey novaops", "novaops"],
        echo     "tts_provider": "google",
        echo     "tts_voice": "en-US-Neural2-F",
        echo     "sample_rate": 48000,
        echo     "buffer_seconds": 15
        echo   },
        echo   "notion": {
        echo     "token": "ADD_YOUR_NOTION_TOKEN_HERE",
        echo     "databases": {
        echo       "tasks": "YOUR_NOTION_TASK_DB_ID",
        echo       "meetings": "YOUR_NOTION_MEETING_DB_ID",
        echo       "influencers": "YOUR_NOTION_INFLUENCER_DB_ID"
        echo     }
        echo   },
        echo   "google": {
        echo     "calendar_id": "YOUR_GOOGLE_CALENDAR_ID",
        echo     "credentials_file": "utils/google_credentials.json"
        echo   },
        echo   "serp": {
        echo     "api_key": "YOUR_SERPAPI_KEY"
        echo   },
        echo   "log_level": "info",
        echo   "temp_audio_dir": "temp/audio",
        echo   "log_dir": "logs",
        echo   "company": {
        echo     "team_members": ["Bruce", "Landon", "Dylan"],
        echo     "product_name": "MystiConnect"
        echo   }
        echo }
    ) > novaops-discord\utils\settings.json
)

:: Create a placeholder auth.py if it doesn't exist
if not exist "novaops-discord\utils\auth.py" (
    echo Creating placeholder auth.py file...
    (
        echo import os
        echo import json
        echo import logging
        echo from pathlib import Path
        echo from typing import Dict, Any, Optional, List
        echo.
        echo # Configure logging
        echo os.makedirs("logs", exist_ok=True^)
        echo logging.basicConfig(
        echo     level=logging.INFO,
        echo     format='%%(asctime)s - %%(name)s - %%(levelname)s - %%(message)s',
        echo     handlers=[
        echo         logging.StreamHandler(),
        echo         logging.FileHandler(filename='logs/novaops.log', encoding='utf-8'^)
        echo     ]
        echo ^)
        echo logger = logging.getLogger('novaops.auth'^)
        echo.
        echo # Paths
        echo ROOT_DIR = Path(__file__^).parent.parent
        echo SETTINGS_PATH = ROOT_DIR / 'utils' / 'settings.json'
        echo.
        echo def load_settings() -^> Dict[str, Any]:
        echo     """Load settings from settings.json"""
        echo     try:
        echo         if not os.path.exists(SETTINGS_PATH^):
        echo             logger.error(f"Settings file not found at {SETTINGS_PATH}"^)
        echo             return {}
        echo             
        echo         with open(SETTINGS_PATH, 'r', encoding='utf-8'^) as f:
        echo             settings = json.loads(f.read(^)^)
        echo             logger.info("Settings loaded successfully"^)
        echo             return settings
        echo     except Exception as e:
        echo         logger.error(f"Failed to load settings: {str(e^)}"^)
        echo         return {}
        echo.
        echo def get_discord_token() -^> str:
        echo     """Get Discord token from settings"""
        echo     settings = load_settings()
        echo     token = settings.get('discord', {}^).get('token'^)
        echo     return token
        echo.
        echo def get_notion_credentials() -^> Dict[str, Any]:
        echo     """Get Notion API credentials"""
        echo     settings = load_settings()
        echo     return {
        echo         'token': settings.get('notion', {}^).get('token'^),
        echo         'databases': settings.get('notion', {}^).get('databases', {}^)
        echo     }
        echo.
        echo def get_serpapi_key() -^> Optional[str]:
        echo     """Get SerpAPI key for web search"""
        echo     settings = load_settings()
        echo     return settings.get('serp', {}^).get('api_key'^)
        echo.
        echo def get_voice_config() -^> Dict[str, Any]:
        echo     """Get voice configuration"""
        echo     settings = load_settings()
        echo     return {
        echo         'wake_words': settings.get('voice', {}^).get('wake_words', ['hey nova']^),
        echo         'tts_provider': settings.get('voice', {}^).get('tts_provider', 'google'^),
        echo         'tts_voice': settings.get('voice', {}^).get('tts_voice', 'en-US-Neural2-F'^),
        echo         'sample_rate': settings.get('voice', {}^).get('sample_rate', 48000^),
        echo         'buffer_seconds': settings.get('voice', {}^).get('buffer_seconds', 15^)
        echo     }
        echo.
        echo def get_websocket_config() -^> Dict[str, Any]:
        echo     """Get websocket configuration for Node.js - Python communication"""
        echo     settings = load_settings()
        echo     return {
        echo         'port': settings.get('websocket', {}^).get('port', 6789^),
        echo         'host': settings.get('websocket', {}^).get('host', 'localhost'^)
        echo     }
        echo.
        echo def get_authorized_channels() -^> List[str]:
        echo     """Get list of authorized channels"""
        echo     settings = load_settings()
        echo     return settings.get('discord', {}^).get('authorized_channels', []^)
        echo.
        echo def get_admin_roles() -^> List[str]:
        echo     """Get list of admin roles"""
        echo     settings = load_settings()
        echo     return settings.get('discord', {}^).get('admin_roles', ['Admin']^)
        echo.
        echo def create_default_dirs():
        echo     """Create default directories"""
        echo     os.makedirs("logs", exist_ok=True^)
        echo     os.makedirs("temp/audio", exist_ok=True^)
        echo.
        echo # Initialize
        echo create_default_dirs()
    ) > novaops-discord\utils\auth.py
)

echo.
echo =============================================
echo Directory structure fixed!
echo.
echo Next steps:
echo 1. Run INSTALL_CORE_DEPS.bat to install dependencies
echo 2. Run DIAGNOSE.bat again to check if issues are resolved
echo 3. If everything passes, run RUN_STABLE.bat
echo =============================================

ENDLOCAL 