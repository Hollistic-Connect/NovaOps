# 🚀 NovaOps Quickstart Guide

Welcome to **NovaOps** - MystiConnect's Autonomous Executive System!

## 📋 Prerequisites

- Python 3.8 or higher
- 8GB+ RAM (for local LLM)
- Discord account and server
- 5GB disk space (for LLM models)

## ⚡ Quick Setup (5 minutes)

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Discord Bot

Your Discord token has been saved to: `novaops-discord/utils/settings.json`

To invite the bot to your server:
1. Go to https://discord.com/developers/applications
2. Select your bot application
3. Go to OAuth2 → URL Generator
4. Select `bot` and `applications.commands` scopes
5. Select necessary permissions (Administrator recommended)
6. Use the generated URL to invite the bot

### 3. Download AI Models (Optional but Recommended)

```bash
# Install huggingface CLI
pip install huggingface-hub

# Download Mistral 7B (4GB)
huggingface-cli download TheBloke/Mistral-7B-Instruct-v0.1-GGUF mistral-7b-instruct-v0.1.Q4_K_M.gguf --local-dir ./models
```

### 4. Start NovaOps

```bash
# Start all components
python start_novaops.py

# Or start individually:
python start_novaops.py --no-discord    # Web dashboard only
python start_novaops.py --no-dashboard  # Discord bot only
```

## 🎯 First Steps

### 1. Test the System

```bash
python test_novaops_full.py
```

### 2. Access Web Dashboard

Open http://localhost:5000 in your browser

Features:
- Real-time system monitoring
- Module status overview
- Chat with ANONOVA
- Performance metrics
- Active alerts

### 3. Use Discord Commands

In your Discord server:

```
/help              - Show all commands
/nova Hello!       - Chat with ANONOVA
/status           - System status
/task add         - Add a task
/view-tasks       - View tasks
```

## 🧩 Core Components

### 1. **Brain Integration** 🧠
Central coordinator for all 24 NovaOps modules

### 2. **Discord Bot** 🤖
- 40+ slash commands
- Voice transcription support
- Natural language interface
- Role-based permissions

### 3. **Web Dashboard** 🌐
- Real-time monitoring
- Interactive AI chat
- System metrics
- Alert management

### 4. **Local LLM** 🤖
- Privacy-focused AI
- Mistral 7B or Llama 3
- No external API calls
- Context-aware responses

## 📱 Essential Discord Commands

### Task Management
```
/task add [details]      - Create new task
/task list              - View all tasks
/task complete [id]     - Mark task done
/task summary           - Task statistics
```

### AI & ANONOVA
```
/nova [question]        - Natural language chat
/ask-anonova           - Ask specific questions
/ai-check              - Check AI status
```

### System Operations
```
/status                - Full system status
/agent-report [name]   - Module reports
/bug-report            - Report issues
```

### Campaign & Marketing
```
/brand-check [content]     - Check brand alignment
/generate-content [type]   - AI content creation
/campaign-status          - View campaigns
```

## 🔧 Configuration

### API Keys (Optional)
Add to `config/api_config.py`:
- Stripe API key
- Gmail credentials
- Twilio account
- MongoDB URI

### Permissions
Edit `novaops-discord/utils/settings.json`:
```json
{
  "discord": {
    "superusers": ["your_discord_id"],
    "full_access_users": ["user1", "user2"]
  }
}
```

## 🚨 Troubleshooting

### Discord Bot Not Responding
1. Check token in settings.json
2. Verify bot has proper permissions
3. Check console for errors
4. Ensure slash commands are synced (may take 1 hour)

### LLM Not Working
1. Verify models are downloaded to `./models/`
2. Check available RAM (needs 4-8GB)
3. Try CPU-only mode if GPU issues
4. Check console for model loading errors

### Web Dashboard Issues
1. Ensure port 5000 is not in use
2. Check Flask is installed
3. Verify NovaOps modules loaded
4. Check browser console for errors

## 📊 System Architecture

```
NovaOps
├── Core Modules (11)
│   ├── Task Manager
│   ├── Finance Controller
│   ├── Legal Tracker
│   └── ...
├── Sacred Modules (9)
│   ├── Team Mediator
│   ├── Spiritual Guardian
│   └── ...
├── Executive Modules (4)
│   ├── Real-time Monitor
│   ├── Decision Engine
│   └── ...
└── Integrations
    ├── Discord Bot
    ├── Web Dashboard
    └── Local LLM
```

## 🎉 Success Indicators

You'll know NovaOps is working when:
- ✅ Web dashboard shows "System Health > 90%"
- ✅ Discord bot responds to `/help`
- ✅ ANONOVA chat responds intelligently
- ✅ Test suite shows > 80% pass rate
- ✅ No critical alerts in dashboard

## 📚 Next Steps

1. **Explore Modules**: Try different Discord commands
2. **Customize AI**: Tune ANONOVA's personality
3. **Add Integrations**: Connect external APIs
4. **Monitor Performance**: Use dashboard analytics
5. **Build Workflows**: Create cross-module automations

## 🆘 Support

- Check logs in terminal for detailed errors
- Run `python test_novaops_full.py` for diagnostics
- Review module documentation in `/docs`
- Discord community: [Coming Soon]

---

**Welcome to the future of autonomous business operations with NovaOps!** ✨🚀 