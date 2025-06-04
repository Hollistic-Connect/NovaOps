"""
Quick NovaOps Feature Check
"""

import os
import json
from pathlib import Path
from datetime import datetime

def check_bot_status():
    """Check if bot is running"""
    print("\n🤖 Bot Status:")
    
    # Check latest log
    log_file = Path("logs/bot.log")
    if log_file.exists():
        # Get last few lines
        with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
            lines = f.readlines()
            recent_lines = lines[-10:]
            
        for line in recent_lines:
            if "Logged in as NovaOps" in line:
                print("  ✅ Bot is logged in to Discord")
            if "Bot is fully ready" in line:
                print("  ✅ Bot is fully ready")
            if "Application commands synced" in line:
                print("  ✅ Slash commands synced to Discord")

def check_discord_commands():
    """List all available Discord commands"""
    print("\n💬 Available Discord Commands:")
    
    commands = {
        "Basic": [
            "/help - Show all commands",
            "/status - System status",
        ],
        "Tasks": [
            "/add-task - Add new task",
            "/view-tasks - View all tasks",
            "/complete-task - Mark task done",
            "/task-summary - Task overview",
        ],
        "AI Features": [
            "/ai-check - Check AI status",
            "/ask-anonova - Ask AI anything",
        ],
        "Meetings": [
            "/join-meeting - Start recording",
            "/end-meeting - Stop & summarize",
            "/meeting-log - View past meetings",
        ],
        "System": [
            "/agent-report - Agent status",
            "/bug-report - Report issues",
            "/audit-log - View system log",
        ]
    }
    
    for category, cmds in commands.items():
        print(f"\n  {category}:")
        for cmd in cmds:
            print(f"    {cmd}")

def check_ai_setup():
    """Check if AI is configured"""
    print("\n🤖 AI Configuration:")
    
    api_key = os.environ.get("OPENAI_API_KEY", "")
    if api_key and api_key.startswith("sk-"):
        print(f"  ✅ OpenAI API key set (sk-...{api_key[-4:]})")
        print("  ✅ /ask-anonova command will work with AI responses")
    else:
        print("  ❌ OpenAI API key not set")
        print("  → To enable AI responses:")
        print("    1. Get API key from https://platform.openai.com/api-keys")
        print("    2. Run: $env:OPENAI_API_KEY = 'your-key-here'")

def check_memory_files():
    """Check memory system"""
    print("\n📁 Memory System:")
    
    files = {
        "memory/state.json": "System state",
        "memory/audit_log.md": "Audit log",
        "memory/today_plan.md": "Today's plan",
        "memory/tasks/active.json": "Active tasks",
    }
    
    for file, desc in files.items():
        path = Path(file)
        if path.exists():
            print(f"  ✅ {desc} exists")
        else:
            print(f"  ❌ {desc} missing")

def check_automations():
    """Check automation status"""
    print("\n⏰ Automations:")
    
    # Check state.json for automation status
    state_file = Path("memory/state.json")
    if state_file.exists():
        try:
            with open(state_file, 'r') as f:
                state = json.load(f)
            
            if 'automations' in state:
                print("  ✅ Automation state tracked")
            else:
                print("  ⚠️ No automation data in state")
        except:
            print("  ⚠️ Could not read state file")
    
    print("\n  Scheduled Tasks:")
    print("    • Daily reports at 9:00 AM")
    print("    • Weekly task review on Mondays")
    print("    • Agent heartbeat every 5 minutes")

def main():
    print("="*60)
    print("🚀 NovaOps Quick Status Check")
    print("="*60)
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    check_bot_status()
    check_discord_commands()
    check_ai_setup()
    check_memory_files()
    check_automations()
    
    print("\n" + "="*60)
    print("📋 How to Test Everything:")
    print("="*60)
    
    print("\n1️⃣ Test Discord Commands:")
    print("   • Go to Discord")
    print("   • Type / to see all commands")
    print("   • Try /help first")
    print("   • Test /add-task to create a task")
    print("   • Use /view-tasks to see it")
    
    print("\n2️⃣ Test AI Features:")
    print("   • Set OpenAI API key (see above)")
    print("   • Use /ask-anonova question:'What is NovaOps?'")
    print("   • Try /ai-check to see AI status")
    
    print("\n3️⃣ Test Automations:")
    print("   • Tasks are saved in memory/tasks/")
    print("   • Audit log tracks all changes")
    print("   • State persists across restarts")
    
    print("\n" + "="*60)

if __name__ == "__main__":
    main() 