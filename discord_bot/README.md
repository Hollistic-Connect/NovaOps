# NovaOps Discord Command Center

A comprehensive Discord bot that serves as the command center for the NovaOps AI system. This bot provides slash commands for AI interaction, task management, meeting transcription, team collaboration, and system diagnostics.

## Features

### 🧠 AI Integration
- **`/ask`** - Ask NovaOps AI questions with full context
- **`/chat`** - Start extended AI conversations
- **`/brainstorm`** - Collaborate with AI on ideas
- **`/summarize-meeting`** - AI-powered meeting summaries

### 📋 Task Management
- **`/create-task`** - Create tasks in NovaOps system
- **`/assign`** - Assign tasks to team members
- **`/list-tasks`** - View and filter tasks

### 🎤 Meeting Tools
- **`/start-recording`** - Record voice channels with transcription
- **`/stop-recording`** - Stop recording and get AI analysis
- **`/log`** - Quick insight logging
- **`/recording-status`** - Check active recordings

### 👥 Team Collaboration
- **`/notify`** - Send team notifications
- **`/standup`** - Daily standup templates
- **`/schedule`** - Schedule meetings
- **`/team-status`** - Check member availability
- **`/reminder`** - Set team reminders

### 🔧 System Diagnostics
- **`/status`** - Check NovaOps system health
- **`/health-check`** - Comprehensive diagnostics
- **`/performance`** - Performance metrics
- **`/logs`** - View system logs

### ❓ Help & Documentation
- **`/help`** - Comprehensive command help
- **`/examples`** - Example workflows

## Installation

### Prerequisites
- Python 3.8 or higher
- Discord Bot Token
- NovaOps system running

### Setup Steps

1. **Install Dependencies**
   ```bash
   cd discord_bot
   pip install -r requirements.txt
   ```

2. **Configure Bot Token**
   
   **Option A: Environment Variable**
   ```bash
   export DISCORD_TOKEN="your_discord_bot_token_here"
   ```
   
   **Option B: Create .env file**
   ```
   DISCORD_TOKEN=your_discord_bot_token_here
   OPENAI_API_KEY=your_openai_key_here
   DISCORD_GUILD_IDS=123456789,987654321
   ```

3. **Run the Bot**
   ```bash
   python bot.py
   ```

## Configuration

### Environment Variables
- `DISCORD_TOKEN` - Your Discord bot token (required)
- `OPENAI_API_KEY` - OpenAI API key for transcription (optional)
- `DISCORD_GUILD_IDS` - Comma-separated guild IDs for faster command sync
- `LOG_LEVEL` - Logging level (DEBUG, INFO, WARNING, ERROR)
- `VOICE_ENABLED` - Enable voice features (true/false)

### Directory Structure
```
discord_bot/
├── bot.py                 # Main bot file
├── config.py              # Configuration handler
├── requirements.txt       # Dependencies
├── cogs/                  # Command modules
│   ├── ai_chat.py        # AI interaction commands
│   ├── tasks.py          # Task management
│   ├── meetings.py       # Voice recording & transcription
│   ├── team.py           # Team collaboration
│   ├── diagnostics.py    # System diagnostics
│   └── help_commands.py  # Help system
├── utils/                # Utility modules
│   ├── logger.py         # Logging utilities
│   ├── ai_connector.py   # NovaOps AI interface
│   └── transcriber.py    # Voice transcription
└── logs/                 # Log files
    ├── meeting_logs/     # Meeting transcripts
    └── task_logs/        # Task activity logs
```

## Usage Examples

### Getting Started
1. Check system: `/status`
2. Ask AI: `/ask What can you help me with?`
3. Create task: `/create-task Set up development environment priority:high`
4. Start recording: `/start-recording`

### Meeting Workflow
1. Schedule: `/schedule Sprint Planning 2025-01-15 14:00`
2. Record: `/start-recording`
3. Log insights: `/log Great idea about mobile features category:idea`
4. Stop & analyze: `/stop-recording`
5. Review: `/summarize-meeting`
6. Create tasks: `/create-task Implement mobile login assignee:Dylan`

### Daily Team Routine
1. Morning standup: `/standup`
2. Check health: `/status`
3. Review tasks: `/list-tasks status:open`
4. AI planning: `/ask What should I prioritize today?`
5. Team updates: `/notify Daily deployment at 3 PM priority:normal`

## Integration with NovaOps

The Discord bot integrates seamlessly with your existing NovaOps system:

- **AI Connector**: Routes questions to NovaOps brain
- **Task Manager**: Creates and manages tasks in NovaOps
- **Knowledge Base**: Logs insights and meeting notes
- **System Status**: Monitors NovaOps component health

## Voice Features

### Transcription
- Uses OpenAI Whisper API (if configured)
- Fallback to Google Speech Recognition
- Real-time transcription during meetings
- Automatic punctuation and formatting

### Meeting Analysis
- Extracts action items automatically
- Identifies decisions made
- Generates meeting summaries
- Saves to searchable logs

## Security & Permissions

### Required Bot Permissions
- Send Messages
- Use Slash Commands
- Connect to Voice Channels
- Speak in Voice Channels
- Create Public Threads
- Add Reactions

### Data Handling
- Meeting transcripts saved locally
- No sensitive data transmitted externally
- Configurable data retention
- User privacy respected

## Troubleshooting

### Common Issues

**Bot doesn't respond to commands**
- Check bot permissions in Discord
- Verify token is correct
- Check `/status` for system health

**Voice recording not working**
- Ensure PyNaCl is installed: `pip install PyNaCl`
- Check voice channel permissions
- Verify bot can connect to voice

**AI responses are slow**
- Check NovaOps system status
- Verify network connectivity
- Monitor system resources

**Commands not showing up**
- Wait 1-2 minutes for Discord sync
- Try restarting the bot
- Check guild IDs configuration

### Log Files
- Discord bot logs: `logs/discord_bot_YYYYMMDD.log`
- Command usage: `logs/commands_YYYYMM.log`
- Error logs: `logs/errors_YYYYMM.log`
- Meeting logs: `logs/meeting_logs/`

## Development

### Adding New Commands
1. Create command in appropriate cog file
2. Use `@nextcord.slash_command` decorator
3. Add proper error handling
4. Update help documentation

### Testing
- Use a test Discord server
- Set `DISCORD_GUILD_IDS` for faster sync
- Monitor logs for errors
- Test with different user permissions

## Support

For support and questions:
1. Check `/help` in Discord for command help
2. Review log files for error details
3. Verify NovaOps system integration
4. Check Discord bot permissions

## Version History

- **v1.0.0** - Initial release with full command set
- Comprehensive AI integration
- Voice recording and transcription
- Task management system
- Team collaboration tools
- System diagnostics and monitoring 