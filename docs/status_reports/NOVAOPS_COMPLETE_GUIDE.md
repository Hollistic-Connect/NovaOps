# 🚀 NovaOps Complete Guide & Testing Instructions

## ✅ Current Status
- **Bot Status**: ✅ Online and running
- **Discord Connection**: ✅ Connected to MystiConnect server
- **Slash Commands**: ✅ All 30+ commands registered
- **AI Integration**: ✅ OpenAI API key configured
- **Memory System**: ✅ All files created and ready

## 📋 All Available Commands

### 1️⃣ Basic Commands
- `/help` - Shows all available commands with descriptions
- `/status` - Check NovaOps system status

### 2️⃣ Task Management
- `/add-task` - Opens a modal to add a new task with:
  - Task description
  - Priority (high/medium/low)
  - Assignee
  - Additional notes
- `/view-tasks` - View all tasks with filter dropdown for:
  - All tasks
  - Pending
  - In Progress
  - Completed
  - High Priority
  - My Tasks
- `/complete-task [task_id]` - Mark a task as complete
- `/delete-task [task_id]` - Delete a task (restricted to superusers)
- `/reassign-task [task_id] [assignee]` - Reassign task to someone else
- `/task-summary` - Get overview of all tasks
- `/today-plan` - View or update today's plan

### 3️⃣ AI Features (ANONOVA)
- `/ai-check` - Check AI system status (OpenAI, ANONOVA)
- `/ask-anonova [question]` - Ask the AI anything! Examples:
  - "What is MystiConnect?"
  - "Help me plan a marketing campaign"
  - "Generate ideas for social media"
- `/tune-anonova [parameter] [value]` - Tune AI settings (superuser only)
- `/anonova-log [hours]` - View AI interaction logs

### 4️⃣ Meeting & Transcription
- `/join-meeting` - Bot joins your voice channel and starts recording
- `/end-meeting` - Ends meeting and generates summary
- `/approve-meeting` - Approve and save meeting summary
- `/discard-meeting` - Discard meeting summary
- `/meeting-log [days]` - View past meeting logs

### 5️⃣ Campaign Management
- `/add-campaign [name] [type] [start_date]` - Add new campaign
  - Types: social, email, guerrilla, event, content
- `/campaign-status [campaign]` - Check campaign status
- `/campaign-report [campaign_id]` - Generate detailed report
- `/submit-scroll [platform] [content] [schedule]` - Submit social content
- `/brand-check [content] [type]` - Check brand consistency

### 6️⃣ System & Operations
- `/agent-report [agent]` - Get agent status reports
  - Options: all, task_master, ai_monitor, app_health, bug_tracker
- `/restart-agent [agent]` - Restart a specific agent
- `/cron-log [hours]` - View scheduled job logs
- `/bug-report [title] [description] [severity]` - Report a bug

### 7️⃣ Memory & Control
- `/log-note [note] [category]` - Log a note to system memory
- `/view-memory [category] [days]` - View system memory
- `/audit-log [days]` - View system audit log
- `/shutdown` - Shutdown NovaOps (superuser only, with confirmation)
- `/override [action] [reason]` - Override system safety (superuser only)

## 🧪 How to Test Everything

### Test 1: Basic Commands
```
1. In Discord, type /help
2. Try /status to see system status
```

### Test 2: Task Management
```
1. Use /add-task
   - Fill in the modal with a test task
   - Set priority to "high"
   - Assign to yourself
2. Use /view-tasks
   - Try the dropdown filter
   - Select "High Priority"
3. Use /task-summary to see overview
4. Use /complete-task with the task ID
```

### Test 3: AI Features
```
1. Use /ai-check to verify AI is working
2. Try /ask-anonova with these questions:
   - "What is NovaOps?"
   - "Help me create a social media post about AI"
   - "What are the benefits of MystiConnect?"
3. Check /anonova-log to see interaction history
```

### Test 4: Meeting Features
```
1. Join a voice channel in Discord
2. Use /join-meeting
3. Talk for a bit (or play some audio)
4. Use /end-meeting
5. Review the summary and /approve-meeting
6. Check /meeting-log to see it saved
```

### Test 5: System Features
```
1. Use /agent-report all
2. Try /bug-report to report a test issue
3. Use /log-note to save a note
4. Check /audit-log to see system activity
```

## 🔧 Automatic Features

### 1. Task Persistence
- All tasks are saved to `memory/tasks/active.json`
- Completed tasks move to `memory/tasks/archive.json`
- Tasks persist across bot restarts

### 2. Scheduled Automations
- **Daily Report**: Runs at 9:00 AM
- **Weekly Review**: Runs Monday at 10:00 AM
- **Agent Heartbeat**: Every 5 minutes
- **Auto-save**: State saved every 10 minutes

### 3. AI Monitoring
- Monitors OpenAI API latency
- Tracks API errors and availability
- Automatic fallback to ANONOVA if OpenAI fails
- Cost tracking and optimization

### 4. Audit Trail
- All commands logged to `memory/audit_log.md`
- User actions tracked with timestamps
- System changes recorded
- Permission violations logged

### 5. Smart Routing
The Brain automatically routes commands:
- "ai" keywords → AI Monitor agent
- "task" keywords → Task Master agent
- "bug" keywords → Bug Tracker agent
- "health" keywords → App Health agent

## 🛡️ Permission System

### Superuser Commands (Dylan only)
- `/delete-task` - Delete any task
- `/tune-anonova` - Modify AI settings
- `/shutdown` - Shutdown system
- `/override` - Override safety features
- `/restart-agent` - Restart system agents

### Regular User Commands
- All other commands are available to everyone
- Task creation and viewing
- AI interactions
- Meeting features
- Reporting features

## 📁 File Structure

### Memory Files
- `memory/state.json` - Current system state
- `memory/audit_log.md` - All system changes
- `memory/today_plan.md` - Daily plan
- `memory/tasks/active.json` - Active tasks
- `memory/tasks/archive.json` - Completed tasks
- `memory/meeting_logs/` - Meeting transcripts
- `memory/insights/` - AI-generated insights

### Log Files
- `logs/bot.log` - Main bot activity
- `logs/novaops.log` - NovaOps system logs
- `novaops-discord/logs/novaops.log` - Discord integration logs

## 🚨 Troubleshooting

### Bot Not Responding?
1. Check if bot shows online in Discord
2. Try /help command
3. Check logs/bot.log for errors

### AI Not Working?
1. Verify OpenAI key is set
2. Use /ai-check to test
3. Check for API errors in logs

### Commands Not Showing?
1. Kick and re-invite the bot
2. Wait 1 hour for global sync
3. Try in a different channel

## 🎯 Quick Start Checklist

- [x] Bot is running
- [x] Connected to Discord
- [x] OpenAI API key set
- [ ] Test /help command
- [ ] Create a task with /add-task
- [ ] Ask AI with /ask-anonova
- [ ] Check /status
- [ ] Review /audit-log

## 💡 Pro Tips

1. **Use Modals**: Commands like /add-task open nice forms
2. **Filter Tasks**: /view-tasks has a dropdown filter
3. **AI Context**: Give ANONOVA context for better answers
4. **Meeting Notes**: Let meetings run 30+ seconds for good summaries
5. **Check Logs**: /audit-log shows everything that happened

---

**Bot is currently ONLINE and ready to use!** 🟢

Go to Discord and start with `/help` to see everything in action! 