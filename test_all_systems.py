#!/usr/bin/env python3
"""
Test all NovaOps systems
"""

import os
import sys
import asyncio
import requests
from pathlib import Path
from datetime import datetime

# Add parent directory to path
sys.path.append(str(Path(__file__).parent))

def print_header(text):
    """Print a section header"""
    print(f"\n{'='*60}")
    print(f"🧪 {text}")
    print(f"{'='*60}")

def test_env_file():
    """Test .env file configuration"""
    print_header("Testing Environment Configuration")
    
    if not Path('.env').exists():
        print("❌ .env file not found")
        return False
    
    # Load environment variables
    from dotenv import load_dotenv
    load_dotenv()
    
    # Check critical variables
    discord_token = os.getenv('DISCORD_TOKEN', '')
    if discord_token and len(discord_token) > 50:
        print(f"✅ Discord token configured: {discord_token[:10]}...{discord_token[-10:]}")
    else:
        print("❌ Discord token not configured")
        return False
    
    llm_type = os.getenv('LLM_TYPE', '')
    if llm_type == 'mistral':
        print("✅ LLM configured to use Mistral")
    else:
        print(f"❌ LLM type: {llm_type} (should be 'mistral')")
    
    return True

def test_ollama():
    """Test Ollama service"""
    print_header("Testing Ollama Service")
    
    try:
        response = requests.get("http://localhost:11434/api/tags")
        if response.status_code == 200:
            print("✅ Ollama service is running")
            
            # Check for Mistral model
            models = response.json().get('models', [])
            mistral_models = [m for m in models if 'mistral' in m['name'].lower()]
            
            if mistral_models:
                print(f"✅ Mistral model available: {mistral_models[0]['name']}")
                return True
            else:
                print("❌ Mistral model not found")
                print("   Run: ollama pull mistral:7b-instruct")
                return False
        else:
            print("❌ Ollama service returned error")
            return False
    except Exception as e:
        print("❌ Ollama service not running")
        print("   Run: ollama serve")
        return False

def test_discord_bot():
    """Test Discord bot configuration"""
    print_header("Testing Discord Bot")
    
    try:
        # Fix import to use hyphenated directory name
        sys.path.append('novaops-discord')
        from bot import DISCORD_TOKEN, GUILD_IDS
        
        if DISCORD_TOKEN:
            print(f"✅ Discord bot configured")
            print(f"   Token: {DISCORD_TOKEN[:10]}...{DISCORD_TOKEN[-10:]}")
        else:
            print("❌ Discord token not loaded in bot")
            return False
            
        return True
    except Exception as e:
        print(f"❌ Error loading Discord bot: {e}")
        return False

async def test_brain_integration():
    """Test brain integration"""
    print_header("Testing Brain Integration")
    
    try:
        from core.brain_integration import get_brain
        
        brain = get_brain()
        health = brain.get_brain_health()
        
        print(f"✅ Brain Integration loaded")
        print(f"   Module availability: {health['availability_percentage']:.1f}%")
        print(f"   Active modules: {health['active_modules']}/{health['total_modules']}")
        
        # List some modules
        print("\n   Active Modules:")
        for i, (name, module) in enumerate(list(brain.modules.items())[:5]):
            print(f"   - {name}")
        
        return True
    except Exception as e:
        print(f"❌ Error loading brain integration: {e}")
        return False

async def test_mistral_integration():
    """Test Mistral LLM integration"""
    print_header("Testing Mistral Integration")
    
    try:
        from core.llm_local import generate_response
        
        print("🤖 Sending test query to Mistral...")
        response = await generate_response(
            "What is MystiConnect?",
            "MystiConnect is a mystical AI platform"
        )
        
        if response:
            print(f"✅ Mistral responded: {response[:100]}...")
            return True
        else:
            print("❌ No response from Mistral")
            return False
    except Exception as e:
        print(f"❌ Error testing Mistral: {e}")
        return False

def test_web_dashboard():
    """Test web dashboard availability"""
    print_header("Testing Web Dashboard")
    
    try:
        import web_dashboard
        print("✅ Web dashboard module loaded")
        print("   Start with: python web_dashboard.py")
        print("   Access at: http://localhost:5000")
        return True
    except Exception as e:
        print(f"❌ Error loading web dashboard: {e}")
        return False

async def main():
    """Run all tests"""
    print("\n🚀 NovaOps System Test")
    print(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60)
    
    results = {
        "Environment": test_env_file(),
        "Ollama": test_ollama(),
        "Discord Bot": test_discord_bot(),
        "Brain Integration": await test_brain_integration(),
        "Web Dashboard": test_web_dashboard()
    }
    
    # Only test Mistral if Ollama is running
    if results["Ollama"]:
        results["Mistral Integration"] = await test_mistral_integration()
    
    # Summary
    print_header("Test Summary")
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test:.<30} {status}")
    
    print(f"\n📊 Overall: {passed}/{total} tests passed ({passed/total*100:.0f}%)")
    
    if passed == total:
        print("\n🎉 All systems operational! NovaOps is ready to launch!")
        print("\nYou can now run:")
        print("1. Discord Bot: python novaops-discord/bot.py")
        print("2. Web Dashboard: python web_dashboard.py")
        print("3. Full System: python start_novaops.py")
    else:
        print("\n⚠️  Some tests failed. Please address the issues above.")
        
        if not results["Ollama"]:
            print("\n📝 To install Ollama:")
            print("1. Visit: https://ollama.ai/download")
            print("2. Install for Windows")
            print("3. Run: ollama pull mistral:7b-instruct")
            print("4. Start: ollama serve")

if __name__ == "__main__":
    asyncio.run(main()) 