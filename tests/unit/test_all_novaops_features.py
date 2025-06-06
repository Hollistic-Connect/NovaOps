"""
Comprehensive NovaOps Feature Test Script
Tests all commands, automations, and features
"""

import asyncio
import json
import os
from datetime import datetime, timedelta
from pathlib import Path
import sys

# Add paths
sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent / "NovaOps"))

def test_memory_system():
    """Test the memory system files and directories"""
    print("\n🧠 Testing Memory System...")
    memory_checks = {
        "memory/meeting_logs": Path("memory/meeting_logs"),
        "memory/today_plan.md": Path("memory/today_plan.md"),
        "memory/state.json": Path("memory/state.json"),
        "memory/audit_log.md": Path("memory/audit_log.md"),
        "memory/insights": Path("memory/insights"),
        "memory/tasks/active.json": Path("memory/tasks/active.json"),
        "memory/tasks/archive.json": Path("memory/tasks/archive.json")
    }
    
    for name, path in memory_checks.items():
        if path.exists():
            print(f"  ✅ {name} exists")
            if path.is_file() and path.suffix == '.json':
                try:
                    with open(path, 'r') as f:
                        data = json.load(f)
                    print(f"     → Valid JSON with {len(data)} entries")
                except:
                    print(f"     ⚠️ Invalid JSON format")
        else:
            print(f"  ❌ {name} missing")
            # Create missing directories
            if path.suffix == '':
                path.mkdir(parents=True, exist_ok=True)
                print(f"     → Created directory")
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                # Create empty JSON files
                if path.suffix == '.json':
                    with open(path, 'w') as f:
                        json.dump({}, f)
                    print(f"     → Created empty JSON file")
                elif path.suffix == '.md':
                    with open(path, 'w') as f:
                        f.write(f"# {path.stem.replace('_', ' ').title()}\n\nCreated: {datetime.now()}\n")
                    print(f"     → Created markdown file")

def test_agents():
    """Test all agent modules"""
    print("\n🤖 Testing Agents...")
    agents = {
        "task_master": "Task creation, tracking, deadlines",
        "ai_monitor": "AI service monitoring, drift detection",
        "bug_tracker": "Error tracking, GitHub sync",
        "app_health": "Backend health monitoring",
        "ops_commander": "Task plans, cross-agent coordination"
    }
    
    for agent_name, description in agents.items():
        try:
            if agent_name == "ops_commander":
                # This one is in the local agents folder
                from agents import ops_commander
                agent = ops_commander.Agent()
            else:
                # These are in NovaOps.agents
                module = __import__(f"NovaOps.agents.{agent_name}", fromlist=['Agent'])
                agent = module.Agent()
            
            print(f"  ✅ {agent_name}: {description}")
            
            # Test agent methods
            if hasattr(agent, 'get_status'):
                status = agent.get_status()
                print(f"     → Status: {status.get('status', 'unknown')}")
                
        except Exception as e:
            print(f"  ❌ {agent_name}: Failed - {str(e)}")

def test_automations():
    """Test automation modules"""
    print("\n⚙️ Testing Automations...")
    automations = {
        "cron": "Task scheduling",
        "auto_report": "Automated reporting",
        "scheduler": "Agent heartbeat"
    }
    
    for auto_name, description in automations.items():
        try:
            module = __import__(f"automations.{auto_name}", fromlist=[auto_name.title()])
            print(f"  ✅ {auto_name}: {description}")
            
            # Check for key classes
            if auto_name == "cron" and hasattr(module, 'Cron'):
                cron = module.Cron()
                print(f"     → Cron initialized with {len(cron.schedules)} schedules")
            elif auto_name == "auto_report" and hasattr(module, 'AutoReport'):
                report = module.AutoReport()
                print(f"     → AutoReport ready")
            elif auto_name == "scheduler" and hasattr(module, 'Scheduler'):
                scheduler = module.Scheduler()
                print(f"     → Scheduler initialized")
                
        except Exception as e:
            print(f"  ❌ {auto_name}: Failed - {str(e)}")

def test_discord_commands():
    """List all Discord slash commands that should be available"""
    print("\n💬 Discord Slash Commands to Test:")
    
    commands = {
        "Task & Project": [
            "/add-task - Add a new task with modal UI",
            "/view-tasks - View tasks with filter dropdown",
            "/complete-task - Mark task as complete",
            "/delete-task - Delete a task (restricted)",
            "/reassign-task - Reassign task to someone",
            "/task-summary - Get task overview",
            "/today-plan - View/update today's plan"
        ],
        "System & Ops": [
            "/status - Check NovaOps system status",
            "/agent-report - Get detailed agent reports",
            "/restart-agent - Restart specific agent",
            "/cron-log - View scheduled job logs",
            "/bug-report - Report a bug"
        ],
        "Meeting & Transcription": [
            "/join-meeting - Start meeting recording",
            "/end-meeting - End and summarize meeting",
            "/approve-meeting - Approve meeting summary",
            "/discard-meeting - Discard meeting summary",
            "/meeting-log - View past meetings"
        ],
        "Campaign": [
            "/add-campaign - Add marketing campaign",
            "/campaign-status - Check campaign status",
            "/campaign-report - Generate campaign report",
            "/submit-scroll - Submit social content",
            "/brand-check - Check brand consistency"
        ],
        "ANONOVA AI": [
            "/ai-check - Check AI system status",
            "/tune-anonova - Tune AI parameters (superuser)",
            "/ask-anonova - Ask ANONOVA anything",
            "/anonova-log - View AI interaction logs"
        ],
        "Memory & Control": [
            "/log-note - Log note to memory",
            "/view-memory - View system memory",
            "/shutdown - Shutdown system (superuser)",
            "/override - Override safety (superuser)",
            "/audit-log - View audit log"
        ]
    }
    
    for category, cmds in commands.items():
        print(f"\n  📁 {category}:")
        for cmd in cmds:
            print(f"     {cmd}")

def test_brain():
    """Test the brain routing system"""
    print("\n🧠 Testing Brain (Master Router)...")
    try:
        from core import brain
        
        # Test command routing
        test_commands = [
            ("check ai status", "ai_monitor"),
            ("create new task", "task_master"),
            ("report bug", "bug_tracker"),
            ("check app health", "app_health")
        ]
        
        for cmd, expected_agent in test_commands:
            result = brain.run_command(cmd)
            if result.get('status') == 'success':
                agent_used = result.get('agent', 'unknown')
                if agent_used == expected_agent:
                    print(f"  ✅ '{cmd}' → {agent_used}")
                else:
                    print(f"  ⚠️ '{cmd}' → {agent_used} (expected {expected_agent})")
            else:
                print(f"  ❌ '{cmd}' failed")
                
    except Exception as e:
        print(f"  ❌ Brain test failed: {str(e)}")

def test_prompt_protocols():
    """Test prompt protocol files"""
    print("\n📝 Testing Prompt Protocols...")
    protocols = {
        "anonova_prompts.md": "ANONOVA identity & tone",
        "insight_prompts.md": "AI recommendations",
        "task_creation.md": "Task detection from meetings"
    }
    
    for file, description in protocols.items():
        path = Path("prompt_protocols") / file
        if path.exists():
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    content = f.read()
                print(f"  ✅ {file}: {description} ({len(content)} chars)")
            except Exception as e:
                print(f"  ❌ {file}: Error reading file - {str(e)}")
        else:
            print(f"  ❌ {file}: File not found")

def check_openai_setup():
    """Check OpenAI API setup for AI features"""
    print("\n🤖 Testing AI Integration...")
    
    # Check environment variable
    api_key = os.environ.get("OPENAI_API_KEY", "")
    if api_key and api_key.startswith("sk-"):
        print(f"  ✅ OpenAI API key configured (sk-...{api_key[-4:]})")
        
        # Test API connection
        try:
            import openai
            client = openai.OpenAI(api_key=api_key)
            # Simple test call
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": "Say 'NovaOps AI test successful'"}],
                max_tokens=10
            )
            print(f"  ✅ OpenAI API connection successful")
            print(f"     → Response: {response.choices[0].message.content}")
        except Exception as e:
            print(f"  ❌ OpenAI API test failed: {str(e)}")
    else:
        print(f"  ❌ OpenAI API key not configured")
        print(f"     → Set OPENAI_API_KEY environment variable for AI features")

def test_scheduled_tasks():
    """Check scheduled task configurations"""
    print("\n⏰ Testing Scheduled Tasks...")
    
    # Check cron schedules
    try:
        from automations.cron import Cron
        cron = Cron()
        
        # Add test schedules
        test_schedules = [
            {
                "name": "Daily Report",
                "type": "daily",
                "time": "09:00",
                "action": "generate_daily_report"
            },
            {
                "name": "Weekly Review",
                "type": "weekly",
                "day": "monday",
                "time": "10:00",
                "action": "weekly_task_review"
            }
        ]
        
        for schedule in test_schedules:
            cron.add_schedule(schedule)
            print(f"  ✅ {schedule['name']} - {schedule['type']} at {schedule['time']}")
            
    except Exception as e:
        print(f"  ❌ Scheduled tasks test failed: {str(e)}")

def main():
    """Run all tests"""
    print("="*60)
    print("🚀 NovaOps Comprehensive Feature Test")
    print("="*60)
    print(f"Test started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Run all tests
    test_memory_system()
    test_agents()
    test_automations()
    test_brain()
    test_prompt_protocols()
    check_openai_setup()
    test_scheduled_tasks()
    test_discord_commands()
    
    print("\n" + "="*60)
    print("📋 Test Summary")
    print("="*60)
    print("\n✅ To verify Discord commands are working:")
    print("1. Go to your Discord server")
    print("2. Type / to see all commands")
    print("3. Test each command category")
    print("\n✅ To test AI responses with /ask-anonova:")
    print("1. Make sure OPENAI_API_KEY is set")
    print("2. Use: /ask-anonova question:'Your question here'")
    print("\n✅ To verify automations:")
    print("1. Check memory/state.json for agent status")
    print("2. Check logs/novaops.log for scheduled tasks")
    print("3. Monitor memory/audit_log.md for system changes")
    
    print("\n" + "="*60)

if __name__ == "__main__":
    main() 