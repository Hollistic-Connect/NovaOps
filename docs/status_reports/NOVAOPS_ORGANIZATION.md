# NovaOps System Organization

## Project Structure

The NovaOps system has been organized into a clean, modular structure:

```
NovaOps/
├── core/             # Central brain, LLM, tools registry
│   ├── brain.py      # Command routing and orchestration
│   ├── llm.py        # Language model integration
│   └── tools.py      # Tool registry system
├── agents/           # Specialized AI agents
│   ├── ai_monitor.py # Monitors OpenAI/ANONOVA services
│   ├── app_health.py # Checks application endpoints
│   ├── bug_tracker.py # Manages GitHub issues
│   └── task_master.py # Handles tasks and todos
├── discord/          # Discord bot integration
│   ├── client.py     # Discord bot client
│   ├── commands/     # Bot commands
│   └── utils/        # Discord utilities
├── ui/               # Dashboard placeholder
│   ├── index.html    # Simple dashboard UI
│   └── TODO.md       # UI development roadmap
├── automations/      # Background jobs
│   ├── daily_report.py # Generates system reports
│   ├── bug_sync.py     # Syncs GitHub issues
│   └── scheduler.py    # Manages job scheduling
├── memory/           # Persistent state and logging
│   ├── state.json    # System state storage
│   └── logger.py     # Action logging system
├── config/           # Environment variables
│   └── load_env.py   # Loads environment variables
└── data/             # Data storage
    └── reports/      # Generated reports
```

## Core Files

- `novaops_launcher.py` - Main system launcher
- `START_NOVAOPS.bat` - Windows launcher batch file
- `README.md` - Project documentation
- `requirements.txt` - Python dependencies

## Tests Directory

Testing utilities have been moved to the `tests/` directory:

- `test_token.py` - Tests Discord token validation
- `test_discord_bot.py` - Tests Discord bot connectivity
- `test_websocket.py` - Tests WebSocket connection

## File Cleanup

Many redundant batch files exist in this project. We've created a cleanup plan in `FILE_CLEANUP_PLAN.md` that outlines which files can be safely removed after verifying they're not needed.

The new NovaOps structure makes most of these launcher scripts redundant, as we now have a single entry point through `START_NOVAOPS.bat` and `novaops_launcher.py`.

## How to Use

1. Install dependencies: `pip install -r requirements.txt`
2. Create a `.env` file with your API keys (based on `.env.template`)
3. Start the system: Run `START_NOVAOPS.bat` or `python novaops_launcher.py`

## Future Enhancements

1. Complete Dashboard UI
2. Add more specialized agents
3. Enhance LLM integration with LangChain
4. Implement voice command support 