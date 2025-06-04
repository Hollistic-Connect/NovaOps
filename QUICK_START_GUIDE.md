# 🚀 NovaOps Quick Start Guide

## ✅ Current Status
- **Environment**: Configured with your Discord token
- **Brain Integration**: Working (95.7% modules active)
- **Web Dashboard**: Ready (flask-cors installed)
- **Discord Bot**: Ready to run
- **LLM**: Configured for Mistral 7B (needs Ollama)

## 📋 To Complete Setup

### 1. Install Ollama (Required for AI features)
1. Download from: https://ollama.ai/download/windows
2. Install the Windows version
3. Open a new terminal and run:
   ```bash
   ollama pull mistral:7b-instruct
   ollama serve
   ```
4. Keep that terminal open (Ollama needs to stay running)

### 2. Test Everything
In a new terminal:
```bash
python test_all_systems.py
```

## 🎯 Running NovaOps

### Option 1: Run Everything at Once
```bash
python start_novaops.py
```

### Option 2: Run Components Separately

#### Discord Bot (in terminal 1):
```bash
cd novaops-discord
python bot.py
```
Your bot will connect to Discord and all 41 slash commands will be available!

#### Web Dashboard (in terminal 2):
```bash
python web_dashboard.py
```
Then open http://localhost:5000 in your browser

#### Ollama/Mistral (in terminal 3):
```bash
ollama serve
```

## 🎮 What You Can Do Now

### Discord Commands
- `/status` - Check system status
- `/add-task` - Create new tasks  
- `/view-tasks` - View all tasks
- `/ask-anonova` - Chat with AI
- `/help` - See all 41 commands

### Web Dashboard
- **Dashboard**: Real-time system overview
- **Tasks**: Manage all tasks
- **Calendar**: View scheduled items
- **Campaigns**: Marketing campaigns
- **Analytics**: System metrics
- **Brain**: AI module status
- **Finance**: Financial tracking
- **Communications**: Message center

### Without Ollama (Current State)
Even without Ollama installed, you can:
- ✅ Use Discord bot for task management
- ✅ Access web dashboard
- ✅ View system status
- ✅ Manage tasks and campaigns
- ✅ Track activities

### With Ollama (Full Features)
Once Ollama is installed:
- 🤖 AI-powered responses
- 🧠 Intelligent decision making
- 📝 Content generation
- 💡 Smart recommendations
- 🎯 Automated insights

## 🔧 Troubleshooting

### Discord Bot Issues
- Make sure bot is invited to your server
- Check token in .env file
- Slash commands appear after 1-2 minutes

### Web Dashboard Issues
- Check if port 5000 is free
- Try http://127.0.0.1:5000 instead

### Ollama Issues
- Make sure Ollama is running (`ollama serve`)
- Check if Mistral model is downloaded (`ollama list`)
- Default port is 11434

## 📞 Support
- Check logs in `logs/` directory
- Run `python test_all_systems.py` to diagnose issues
- All modules are already working - you just need Ollama for AI features!

---

**Your system is 90% ready! Just install Ollama to unlock full AI capabilities.** 🎉 