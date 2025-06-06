"""
NovaOps Complete System Test
Tests all components to ensure they meet the requirements from the prompt
"""

import os
import sys
import json
import asyncio
import logging
from pathlib import Path
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("novaops.test")

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

def test_core_architecture():
    """Test Core Architecture components"""
    logger.info("Testing Core Architecture...")
    results = {}
    
    # Test brain.py
    try:
        from core import brain
        results["brain.py"] = "✅ Found and imported"
        
        # Test brain functionality
        if hasattr(brain, 'Brain'):
            b = brain.Brain()
            results["brain_class"] = "✅ Brain class exists"
        else:
            results["brain_class"] = "❌ Brain class missing"
    except Exception as e:
        results["brain.py"] = f"❌ Error: {str(e)}"
    
    # Test agents
    agents = ["task_master", "ai_monitor", "bug_tracker", "app_health", "ops_commander"]
    for agent in agents:
        try:
            module = __import__(f"agents.{agent}", fromlist=[agent])
            results[f"agents/{agent}.py"] = "✅ Found and imported"
        except Exception as e:
            results[f"agents/{agent}.py"] = f"❌ Error: {str(e)}"
    
    # Test automations
    automations = ["cron", "auto_report", "scheduler"]
    for auto in automations:
        try:
            module = __import__(f"automations.{auto}", fromlist=[auto])
            results[f"automations/{auto}.py"] = "✅ Found and imported"
        except Exception as e:
            results[f"automations/{auto}.py"] = f"❌ Error: {str(e)}"
    
    # Test memory structure
    memory_files = ["today_plan.md", "state.json", "audit_log.md"]
    for file in memory_files:
        path = Path("memory") / file
        if path.exists():
            results[f"memory/{file}"] = "✅ Exists"
        else:
            results[f"memory/{file}"] = "❌ Missing"
    
    # Test prompt protocols
    protocols = ["anonova_prompts.md", "insight_prompts.md", "task_creation.md"]
    for protocol in protocols:
        path = Path("prompt_protocols") / protocol
        if path.exists():
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    content = f.read()
                results[f"prompt_protocols/{protocol}"] = f"✅ Valid ({len(content)} chars)"
            except Exception as e:
                results[f"prompt_protocols/{protocol}"] = f"❌ Error: {str(e)}"
        else:
            results[f"prompt_protocols/{protocol}"] = "❌ Missing"
    
    # Print results
    for component, status in results.items():
        logger.info(f"{component}: {status}")
    
    return results

def test_discord_integration():
    """Test Discord Integration components"""
    logger.info("Testing Discord Integration...")
    results = {}
    
    # Check Discord bot files
    discord_files = ["bot.py", "slash_commands.py", "novaops_integration.py", "novaops_integration_real.py"]
    for file in discord_files:
        path = Path("novaops-discord") / file
        if path.exists():
            results[f"novaops-discord/{file}"] = "✅ Exists"
        else:
            results[f"novaops-discord/{file}"] = "❌ Missing"
    
    # Check slash commands implementation
    try:
        from novaops_discord import slash_commands
        
        # List of required commands from the prompt
        required_commands = [
            # Task & Project
            "add-task", "view-tasks", "complete-task", "delete-task", "reassign-task",
            "task-summary", "today-plan",
            # System & Ops
            "status", "agent-report", "restart-agent", "cron-log", "bug-report",
            # Meeting & Transcription
            "join-meeting", "end-meeting", "approve-meeting", "discard-meeting", "meeting-log",
            # Campaign
            "add-campaign", "campaign-status", "campaign-report", "submit-scroll", "brand-check",
            # ANONOVA
            "ai-check", "tune-anonova", "ask-anonova", "anonova-log",
            # Memory & Control
            "log-note", "view-memory", "shutdown", "override", "audit-log"
        ]
        
        # Check if commands are implemented
        if hasattr(slash_commands, 'NovaOpsCommands'):
            cog = slash_commands.NovaOpsCommands(None)
            for cmd in required_commands:
                method_name = cmd.replace("-", "_")
                if hasattr(cog, method_name):
                    results[f"/{cmd}"] = "✅ Implemented"
                else:
                    results[f"/{cmd}"] = "❌ Not implemented"
        else:
            results["slash_commands"] = "❌ NovaOpsCommands class not found"
            
    except Exception as e:
        results["slash_commands"] = f"❌ Error: {str(e)}"
    
    # Check permission system
    try:
        from novaops_discord import novaops_integration_real
        if hasattr(novaops_integration_real, 'SUPERUSERS'):
            results["permission_system"] = "✅ Permission system defined"
        else:
            results["permission_system"] = "❌ Permission system missing"
    except:
        results["permission_system"] = "❌ Could not check permissions"
    
    return results

def test_voice_transcription():
    """Test Voice Transcription Intelligence"""
    logger.info("Testing Voice Transcription...")
    results = {}
    
    # Check voice transcription module
    try:
        from novaops_discord import voice_transcription
        results["voice_transcription.py"] = "✅ Found and imported"
        
        if hasattr(voice_transcription, 'VoiceTranscriber'):
            results["VoiceTranscriber"] = "✅ Class exists"
        else:
            results["VoiceTranscriber"] = "❌ Class missing"
            
    except Exception as e:
        results["voice_transcription.py"] = f"❌ Error: {str(e)}"
    
    # Check for whisper support
    try:
        import whisper
        results["whisper"] = "✅ Whisper installed"
    except:
        results["whisper"] = "⚠️ Whisper not installed (will use fallback)"
    
    return results

def test_web_ui():
    """Test Frontend Web UI"""
    logger.info("Testing Web UI...")
    results = {}
    
    # Check UI files
    ui_path = Path("NovaOps/ui/index.html")
    if ui_path.exists():
        results["ui/index.html"] = "✅ Exists"
        
        # Check if it contains required pages
        with open(ui_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        required_pages = [
            "Home Overview",
            "Task Manager", 
            "Meeting Recaps",
            "Campaign Dashboard",
            "ANONOVA Monitoring",
            "Memory + Logs",
            "System Controls"
        ]
        
        for page in required_pages:
            if page in content:
                results[f"UI Page: {page}"] = "✅ Found"
            else:
                results[f"UI Page: {page}"] = "❌ Missing"
    else:
        results["ui/index.html"] = "❌ Missing"
    
    return results

def test_security_and_permissions():
    """Test Security & Legal Enforcement"""
    logger.info("Testing Security & Permissions...")
    results = {}
    
    # Check for audit logging
    audit_log = Path("memory/audit_log.md")
    if audit_log.exists():
        results["audit_log.md"] = "✅ Exists"
    else:
        results["audit_log.md"] = "❌ Missing"
    
    # Check for permission enforcement in code
    try:
        from novaops_discord.novaops_integration_real import NovaOpsDiscord
        novaops = NovaOpsDiscord(None)
        
        if hasattr(novaops, 'check_permissions'):
            results["check_permissions"] = "✅ Method exists"
        else:
            results["check_permissions"] = "❌ Method missing"
            
    except Exception as e:
        results["permission_check"] = f"❌ Error: {str(e)}"
    
    return results

def print_results(category, results):
    """Print test results in a formatted way"""
    print(f"\n{'='*60}")
    print(f"📋 {category}")
    print(f"{'='*60}")
    
    passed = 0
    failed = 0
    warnings = 0
    
    for item, status in results.items():
        print(f"  {item}: {status}")
        if "✅" in status:
            passed += 1
        elif "❌" in status:
            failed += 1
        elif "⚠️" in status:
            warnings += 1
    
    print(f"\nSummary: ✅ {passed} passed, ❌ {failed} failed, ⚠️ {warnings} warnings")
    
    return passed, failed, warnings

def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("🚀 NovaOps Complete System Test")
    print("="*60)
    print(f"Testing against requirements from NovaOps Final Super Prompt")
    print(f"Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    total_passed = 0
    total_failed = 0
    total_warnings = 0
    
    # Run tests
    tests = [
        ("Core Architecture", test_core_architecture),
        ("Discord Integration", test_discord_integration),
        ("Voice Transcription", test_voice_transcription),
        ("Web UI", test_web_ui),
        ("Security & Permissions", test_security_and_permissions)
    ]
    
    for category, test_func in tests:
        try:
            results = test_func()
            passed, failed, warnings = print_results(category, results)
            total_passed += passed
            total_failed += failed
            total_warnings += warnings
        except Exception as e:
            print(f"\n❌ Error running {category} tests: {str(e)}")
            total_failed += 1
    
    # Final summary
    print("\n" + "="*60)
    print("📊 FINAL TEST SUMMARY")
    print("="*60)
    print(f"Total Tests: {total_passed + total_failed + total_warnings}")
    print(f"✅ Passed: {total_passed}")
    print(f"❌ Failed: {total_failed}")
    print(f"⚠️ Warnings: {total_warnings}")
    
    if total_failed == 0:
        print("\n🎉 All critical tests passed! NovaOps is ready to launch!")
    else:
        print(f"\n⚠️ {total_failed} critical issues need to be fixed before launch.")
    
    print("\n" + "="*60)

if __name__ == "__main__":
    main() 