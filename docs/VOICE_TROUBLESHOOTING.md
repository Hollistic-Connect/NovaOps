# MystiConnect AI Voice Recognition Troubleshooting

This guide will help you resolve issues with the voice recognition functionality in the MystiConnect AI Discord bot.

## Common Issues

### 1. Bot joins voice channel but doesn't respond to "Hey Nova" wake word

This is typically caused by missing Python packages for voice recognition. The logs will show warnings like:
- `Porcupine wake word detection not available. Install with: pip install pvporcupine`
- `OpenAI Whisper not available. Install with: pip install openai-whisper`

### 2. Bot doesn't transcribe speech correctly

This can happen if the speech recognition packages aren't installed or if the audio quality is poor.

### 3. Bot doesn't connect to the audio server

The Node.js bot and Python audio server communicate via WebSocket on port 6789. If either component isn't running, they won't be able to connect.

## Solutions

### Installing Missing Voice Packages

Run one of these scripts to install the required voice recognition packages:

- Windows (Batch): `INSTALL_VOICE_PKGS.bat`
- Windows (PowerShell): `INSTALL_VOICE_PKGS.ps1`

These will install:
- `pvporcupine` - For wake word detection
- `openai-whisper` - For high-quality speech transcription
- `elevenlabs` - For TTS voice synthesis
- `langchain` and `langchain-openai` - For voice command processing

### Checking Connections

1. Make sure all three components are running:
   - Node.js audio bot (`RUN_NODE_BOT.bat` or `.ps1`)
   - Python audio server (`RUN_PYTHON_AUDIO.bat` or `.ps1`)
   - Main Discord bot (`RUN_DISCORD_BOT.bat` or `.ps1`)

2. If port 6789 is in use, run `CLEAR_PORTS.bat` to free it up, then restart the components.

3. Check the logs in the `novaops-discord/logs` directory for specific error messages.

### Testing Voice Recognition

1. Join a voice channel in your Discord server
2. Use the `/join` command to make the bot join your voice channel
3. Say "Hey Nova" followed by a command, like "Hey Nova, what time is it?"
4. If the wake word detection isn't working, use the `/wake` command to simulate it

## Advanced Troubleshooting

### Audio Settings

Check `utils/settings.json` to verify the wake words are configured correctly:

```json
"voice": {
  "wake_words": ["hey nova", "nova", "hey novaops", "novaops"],
  "tts_provider": "google",
  "tts_voice": "en-US-Neural2-F",
  "sample_rate": 48000,
  "buffer_seconds": 15
}
```

### Logs

Review these log files for specific errors:
- `logs/node_audio_bot.log` - For Node.js audio capture issues
- `logs/audio_server.log` - For Python audio processing issues
- `logs/novaops.log` - For general bot issues

## Need More Help?

If you continue to experience issues, please reach out to the development team. 