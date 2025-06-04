# MystiConnect Discord Bot - Simplified Setup

## Overview
This is a simplified setup for running just the Discord bot functionality without the voice/audio components. This should help get the basic Discord bot working without any path or dependency issues.

## Files Created

### RUN_BASIC_BOT.bat
The simplest script to run the Discord bot with minimal components. This script:
1. Clears port 6789 (used by the WebSocket server)
2. Starts the WebSocket server (required for the bot to function)
3. Starts the Discord bot

### SUPER_SIMPLE_BOT.bat
A diagnostic script that attempts to detect Python and run the bot. This script:
1. Shows the current directory
2. Clears port 6789
3. Starts the WebSocket server
4. Tries to locate Python
5. Tries both `py` and `python` commands to run the bot

### DISCORD_BOT_ONLY.bat
A minimal script focused solely on running the Discord bot.

## Troubleshooting

### Discord Bot Won't Start
1. Check that your Discord token is valid in `novaops-discord/utils/settings.json`
2. Make sure Python is installed and in your PATH
3. Verify that Node.js is installed for the WebSocket server

### "Path Not Found" Errors
Run the commands manually to pinpoint the issue:
```
cd novaops-discord
node server.js
```

And in another command prompt:
```
cd novaops-discord
py bot.py
```

### WebSocket Connection Issues
Make sure port 6789 is available:
```
netstat -ano | findstr :6789
```

If it shows as in use, kill the process:
```
taskkill /F /PID <PID>
```

## Recovery Options
If you need to restore the original files:
1. Run `RESET_BOT.bat` to restore from backups
2. Run `RESTORE_ORIGINAL.bat` to reset to original state
3. Then run `RUN_SIMPLE.bat` to run the original setup 