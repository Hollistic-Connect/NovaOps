# NovaOps Discord Bot Integration Guide

## 🤖 Complete Discord Bot Integration

The NovaOps Discord bot is now fully integrated with all NovaOps modules, providing a comprehensive command interface for managing MystiConnect operations directly from Discord.

## 🚀 Features

### Core Features
- ✅ **Local LLM Integration** - Uses Mistral 7B/Llama 3 8B instead of OpenAI
- ✅ **Full NovaOps Module Access** - All 24 modules available through Discord
- ✅ **Voice Channel Support** - Meeting transcription and recording (preserved)
- ✅ **Slash Commands** - Modern Discord slash command interface
- ✅ **Security Integration** - Full permission system with role-based access
- ✅ **Real-time Monitoring** - Alerts and notifications from NovaOps
- ✅ **Natural Language Interface** - Chat with ANONOVA using `/nova`

### Available Commands

#### 📋 Task Management
- `/add-task` - Add new tasks with modal interface
- `/view-tasks` - View and filter tasks
- `/complete-task` - Mark tasks as complete
- `/delete-task` - Delete tasks (restricted)
- `/reassign-task` - Reassign tasks to team members
- `/task-summary` - Get task statistics
- `/today-plan` - View/update today's plan

#### 🤖 AI & ANONOVA
- `/nova [query]` - Natural language interface to ANONOVA
- `/ask-anonova` - Ask questions to the AI
- `/ai-check` - Check AI system status
- `/tune-anonova` - Tune AI parameters (superuser only)
- `/anonova-log` - View AI interaction logs

#### 📊 System & Monitoring
- `/status` - Comprehensive system status
- `/agent-report` - Detailed module reports
- `/restart-agent` - Restart specific modules
- `/cron-log` - View scheduled job logs
- `/bug-report` - Report system bugs
- `/audit-log` - View security audit logs

#### 💰 Financial & Legal
- `/financial-summary` - Get financial overview
- `/check-compliance` - Check compliance deadlines
- `/list-entities` - List all LLC entities
- `/check-vesting` - Check founder vesting
- `/ownership-breakdown` - Ownership details
- `/track-flow` - Track money flow

#### 📈 Campaign & Marketing
- `/campaign-status` - Check campaign status
- `/add-campaign` - Create new campaigns
- `/submit-scroll` - Submit social media content
- `/brand-check` - Check brand consistency
- `/content-calendar` - View content calendar
- `/generate-content` - AI-generated content
- `/marketing-analytics` - Marketing metrics

#### 🎙️ Meeting & Transcription
- `/join-meeting` - Start meeting recording
- `/end-meeting` - End and summarize meeting
- `/approve-meeting` - Save meeting summary
- `/discard-meeting` - Discard meeting data
- `/meeting-log` - View past meetings

#### 💾 Memory & Documentation
- `/log-note` - Log notes to system
- `/view-memory` - View system memory
- `/lore-entry` - Add to sacred archives

#### 🛡️ Administration
- `/shutdown` - Shutdown system (superuser)
- `/override` - Override safety (superuser)
- `/start-vesting` - Start vesting (superuser)

## 🔧 Setup Instructions

### 1. Install Dependencies

```bash
# Core Discord dependencies
pip install nextcord websockets

# NovaOps dependencies  
pip install llama-cpp-python transformers torch
```

### 2. Configure Discord Token

Add your Discord bot token to `.env`:
```
DISCORD_TOKEN=your_bot_token_here
```

Or add to `novaops-discord/utils/settings.json`:
```json
{
  "discord": {
    "token": "your_bot_token_here"
  }
}
```

### 3. Download Local LLM Models

```bash
# Install huggingface-cli
pip install huggingface-hub

# Download Mistral 7B (primary)
huggingface-cli download TheBloke/Mistral-7B-Instruct-v0.1-GGUF mistral-7b-instruct-v0.1.Q4_K_M.gguf --local-dir ./models

# Download Llama 3 8B (fallback)
huggingface-cli download TheBloke/Meta-Llama-3-8B-Instruct-GGUF Meta-Llama-3-8B-Instruct.Q4_K_M.gguf --local-dir ./models
```

### 4. Update Bot Integration

To use the new full integration, update your `bot.py`:

1. Replace the import section (around line 97-103) with:
```python
try:
    from novaops_full_integration import NovaOpsDiscord
    from slash_commands import NovaOpsCommands
    logger.info("Successfully imported NovaOps full integration modules")
    NOVAOPS_ENABLED = True
except ImportError as e:
    logger.warning(f"Could not import NovaOps full integration: {e}")
    NOVAOPS_ENABLED = False
```

### 5. Run the Bot

```bash
cd novaops-discord
python bot.py
```

## 🔑 Permission System

### User Roles
- **Superusers**: Full access to all commands (Dylan)
- **Full Access**: Founders (Landon, Bruce)
- **Guest**: Limited to public commands

### Restricted Commands
- `/shutdown` - Superuser only
- `/override` - Superuser only  
- `/tune-anonova` - Superuser only
- `/delete-task` - Superuser only
- `/start-vesting` - Superuser only

## 📡 Voice Features (Preserved)

The bot maintains all existing voice functionality:
- Voice channel connection
- Real-time audio streaming
- Meeting transcription
- WebSocket audio server integration

**Note**: Voice transcription features remain unchanged per your request.

## 🧠 Module Integration

The Discord bot has full access to all NovaOps modules:

### Core Modules
- Task Manager
- Finance Controller
- Legal Tracker
- Communications Assistant
- Gmail API
- Strategy Reminder
- Global Scanner
- Brand AI
- Diagnostics Engine

### Sacred Modules
- Team Mediator
- Spiritual Guardian
- Healing Protocol
- Investor Tracker
- Order Fulfillment
- Purchasing Agent
- MystiVerse Sync
- ANONOVA Tracker
- Lore Archive
- War Room

### Executive Modules
- Real-time Monitor
- Decision Engine
- Executive Dashboard
- Security Guardian

## 🌟 Usage Examples

### Natural Language Queries
```
/nova What's our financial status?
/nova Show me pending tasks
/nova Check team alignment
/nova Any compliance deadlines coming up?
```

### Task Management
```
/task add "Review investor proposals"
/task list
/task complete abc123
/task summary
```

### System Monitoring
```
/status
/agent-report all
/ai-check
```

### Campaign Management
```
/brand-check "Transform your reality with MystiConnect"
/generate-content storyline fracture_launch
/campaign-status all
```

## 🔍 Troubleshooting

### Bot Not Responding
1. Check Discord token is valid
2. Verify bot has proper permissions in server
3. Check logs for errors
4. Ensure all NovaOps modules are loaded

### LLM Not Working
1. Verify models are downloaded to `./models/`
2. Check available RAM (needs ~4-8GB)
3. Try fallback model if primary fails
4. Check GPU availability for faster inference

### Commands Not Showing
1. Bot needs to be invited with `applications.commands` scope
2. Commands may take up to 1 hour to sync globally
3. Try kicking and re-inviting the bot
4. Check for JavaScript errors in Discord

## 🚀 Next Steps

1. **Configure API Keys** (for remaining APIs like Stripe, Gmail)
2. **Test All Commands** in your Discord server
3. **Set Up Monitoring** channels for alerts
4. **Configure Permissions** for team members
5. **Customize Responses** in the integration file

## 📚 Additional Resources

- [NovaOps Documentation](/docs)
- [Discord.js Guide](https://discordjs.guide/)
- [Nextcord Documentation](https://docs.nextcord.dev/)
- [Local LLM Setup Guide](core/llm_local.py)

---

**The NovaOps Discord bot is now your command center for all MystiConnect operations!** 🎉✨ 