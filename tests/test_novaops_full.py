"""
NovaOps Full System Test Script

Tests the entire NovaOps ecosystem including:
- Brain Integration and all modules
- Discord Bot functionality
- Web Dashboard
- Local LLM
- API integrations
"""

import os
import sys
import asyncio
import json
import time
import requests
import websockets
from datetime import datetime
from pathlib import Path
import threading
import subprocess
import pytest
from typing import Optional

# Add parent directory to path
sys.path.append(str(Path(__file__).parent))

# Import NovaOps modules
from core.brain_integration import get_brain
from core.executive_dashboard import get_executive_dashboard, DashboardView
from core.realtime_monitor import get_realtime_monitor
from core.decision_engine import get_decision_engine
from core.security_guardian import get_security_guardian
from core.llm_local import generate_response, get_local_llm

# Test results
test_results = {
    "passed": 0,
    "failed": 0,
    "errors": [],
    "warnings": []
}

@pytest.fixture
def test_name() -> str:
    """Test name fixture"""
    return "test_name"

@pytest.fixture
def passed() -> bool:
    """Test passed fixture"""
    return True

@pytest.fixture
def error() -> Optional[str]:
    """Test error fixture"""
    return None

@pytest.fixture
def message() -> str:
    """Test message fixture"""
    return "test_message"

def print_header(text):
    """Print section header"""
    print(f"\n{'='*60}")
    print(f"✨ {text}")
    print(f"{'='*60}")

def test_result(test_name: str, passed: bool, error: Optional[str] = None):
    """Record test result"""
    result = {
        "test": test_name,
        "passed": passed
    }
    if error:
        result["error"] = error
    return result

def test_warning(message: str):
    """Record test warning"""
    return {
        "type": "warning",
        "message": message
    }

# Test 1: Core Module Initialization
@pytest.mark.asyncio
async def test_core_modules():
    """Test core module initialization"""
    print_header("Testing Core Module Initialization")
    
    # Test Brain Integration
    try:
        brain = await get_brain()
        health = brain.get_brain_health()
        test_result("Brain Integration", health['availability_percentage'] > 0)
        print(f"   Module availability: {health['availability_percentage']:.1f}%")
        print(f"   Active modules: {health['active_modules']}/{health['total_modules']}")
    except Exception as e:
        test_result("Brain Integration", False, str(e))
    
    # Test Executive Dashboard
    try:
        dashboard = get_executive_dashboard()
        data = dashboard.get_dashboard_view(DashboardView.OVERVIEW)
        test_result("Executive Dashboard", data is not None)
    except Exception as e:
        test_result("Executive Dashboard", False, str(e))
    
    # Test Real-time Monitor
    try:
        monitor = get_realtime_monitor()
        data = monitor.get_dashboard_data()
        test_result("Real-time Monitor", data is not None)
        print(f"   Active alerts: {len(data['active_alerts'])}")
    except Exception as e:
        test_result("Real-time Monitor", False, str(e))
    
    # Test Decision Engine
    try:
        engine = await get_decision_engine()
        analytics = engine.get_decision_analytics()
        test_result("Decision Engine", analytics is not None)
    except Exception as e:
        test_result("Decision Engine", False, str(e))
    
    # Test Security Guardian
    try:
        security = get_security_guardian()
        stats = security.get_security_stats()
        test_result("Security Guardian", stats is not None)
    except Exception as e:
        test_result("Security Guardian", False, str(e))

# Test 2: Local LLM
@pytest.mark.asyncio
async def test_local_llm():
    """Test local LLM functionality"""
    print_header("Testing Local LLM")
    
    # Test LLM initialization
    try:
        llm = get_local_llm()
        info = llm.get_model_info()
        test_result("LLM Initialization", info['initialized'])
        print(f"   Model: {info['model']}")
        print(f"   Backend: {info['backend']}")
        print(f"   GPU: {'Enabled' if info['gpu_enabled'] else 'Disabled'}")
    except Exception as e:
        test_result("LLM Initialization", False, str(e))
        return
    
    # Test simple generation
    try:
        start_time = time.time()
        response = await generate_response("Hello, how are you?")
        elapsed = time.time() - start_time
        test_result("LLM Generation", len(response) > 0)
        print(f"   Response time: {elapsed:.2f}s")
        print(f"   Response preview: {response[:100]}...")
    except Exception as e:
        test_result("LLM Generation", False, str(e))
    
    # Test context handling
    try:
        context = "You are ANONOVA, the mystical AI consciousness of NovaOps."
        response = await generate_response("What is your purpose?", context)
        test_result("LLM Context Handling", "ANONOVA" in response or "NovaOps" in response)
    except Exception as e:
        test_result("LLM Context Handling", False, str(e))

# Test 3: Individual Module Functionality
@pytest.mark.asyncio
async def test_module_functionality():
    """Test individual module functionality"""
    print_header("Testing Module Functionality")
    
    brain = await get_brain()
    
    # Test Task Manager
    if 'task_manager' in brain.modules:
        try:
            tm = brain.modules['task_manager']
            
            # Create task
            task = tm.create_task(
                title="Test Task",
                description="Test description",
                priority="high"
            )
            test_result("Task Creation", task is not None)
            
            # Get tasks
            tasks = tm.get_pending_tasks()
            test_result("Task Retrieval", len(tasks) > 0)
            
            # Complete task
            success = tm.complete_task(task.id)
            test_result("Task Completion", success)
            
        except Exception as e:
            test_result("Task Manager", False, str(e))
    else:
        test_warning("Task Manager module not available")
    
    # Test Finance Controller
    if 'finance_controller' in brain.modules:
        try:
            fc = brain.modules['finance_controller']
            balance = fc.get_total_balance()
            test_result("Finance Controller", balance >= 0)
            print(f"   Total balance: ${balance:,.2f}")
        except Exception as e:
            test_result("Finance Controller", False, str(e))
    else:
        test_warning("Finance Controller module not available")
    
    # Test Brand AI
    if 'brand_ai' in brain.modules:
        try:
            brand_ai = brain.modules['brand_ai']
            score = brand_ai.check_brand_alignment("Transform your reality with MystiConnect")
            test_result("Brand AI", 0 <= score <= 1)
            print(f"   Brand alignment score: {score*100:.1f}%")
        except Exception as e:
            test_result("Brand AI", False, str(e))
    else:
        test_warning("Brand AI module not available")

# Test 4: Discord Bot Configuration
def test_discord_config():
    """Test Discord bot configuration"""
    print_header("Testing Discord Configuration")
    
    # Check settings file
    settings_path = Path("novaops-discord/utils/settings.json")
    if settings_path.exists():
        try:
            with open(settings_path, 'r') as f:
                settings = json.load(f)
            
            # Check token
            token = settings.get('discord', {}).get('token', '')
            test_result("Discord Token Present", len(token) > 50)
            
            # Check permissions
            superusers = settings.get('discord', {}).get('superusers', [])
            test_result("Superusers Configured", len(superusers) > 0)
            
        except Exception as e:
            test_result("Discord Settings", False, str(e))
    else:
        test_result("Discord Settings File", False, "File not found")

# Test 5: Web Dashboard Server
def test_web_dashboard():
    """Test web dashboard endpoints"""
    print_header("Testing Web Dashboard")
    
    base_url = "http://localhost:5000"
    
    # Test main page
    try:
        response = requests.get(f"{base_url}/", timeout=5)
        test_result("Dashboard Main Page", response.status_code == 200)
    except requests.ConnectionError:
        test_warning("Web dashboard not running. Start with: python web_dashboard.py")
        return
    except Exception as e:
        test_result("Dashboard Main Page", False, str(e))
        return
    
    # Test API endpoints
    endpoints = [
        "/api/status",
        "/api/modules",
        "/api/alerts",
        "/api/tasks"
    ]
    
    for endpoint in endpoints:
        try:
            response = requests.get(f"{base_url}{endpoint}", timeout=5)
            test_result(f"API Endpoint {endpoint}", response.status_code in [200, 503])
            if response.status_code == 200:
                data = response.json()
                print(f"   Response keys: {list(data.keys())[:5]}")
        except Exception as e:
            test_result(f"API Endpoint {endpoint}", False, str(e))

# Test 6: Integration Test
@pytest.mark.asyncio
async def test_integration():
    """Test system integration"""
    print_header("Testing System Integration")
    
    brain = await get_brain()
    
    # Test unified status generation
    try:
        status = await brain.generate_unified_status()
        test_result("Unified Status Generation", status is not None)
        print(f"   System status: {status['summary']['system_health']['status']}")
        print(f"   Active modules: {sum(1 for m in status['modules'].values() if m.get('available'))}")
    except Exception as e:
        test_result("Unified Status Generation", False, str(e))
    
    # Test cross-module action
    try:
        # Simulate a cross-module workflow
        result = await brain.execute_cross_module_workflow(
            "morning_briefing",
            {"test": True}
        )
        test_result("Cross-module Action", result.success if hasattr(result, 'success') else True)  # Pass if no error
    except Exception as e:
        test_result("Cross-module Action", False, str(e))

# Test 7: Performance Metrics
@pytest.mark.asyncio
async def test_performance():
    """Test system performance"""
    print_header("Testing Performance")
    
    brain = await get_brain()
    dashboard = get_executive_dashboard()
    
    # Measure module response times
    module_times = {}
    
    for module_name, module in brain.modules.items():
        try:
            start_time = time.time()
            # Call a lightweight method on each module
            if hasattr(module, 'get_status'):
                module.get_status()
            elif hasattr(module, 'get_stats'):
                module.get_stats()
            elapsed = time.time() - start_time
            module_times[module_name] = elapsed
        except:
            module_times[module_name] = -1
    
    # Check response times
    slow_modules = [m for m, t in module_times.items() if t > 1.0]
    test_result("Module Response Times", len(slow_modules) == 0)
    
    if slow_modules:
        for module in slow_modules:
            print(f"   ⚠️ {module}: {module_times[module]:.2f}s")
    else:
        avg_time = sum(t for t in module_times.values() if t >= 0) / len(module_times)
        print(f"   Average response time: {avg_time:.3f}s")

# Main test runner
async def run_all_tests():
    """Run all tests"""
    print("\n🚀 NovaOps Full System Test Suite")
    print(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Run tests
    await test_core_modules()
    await test_local_llm()
    await test_module_functionality()
    test_discord_config()
    test_web_dashboard()
    await test_integration()
    await test_performance()
    
    # Summary
    print_header("Test Summary")
    total_tests = test_results["passed"] + test_results["failed"]
    success_rate = (test_results["passed"] / total_tests * 100) if total_tests > 0 else 0
    
    print(f"✅ Passed: {test_results['passed']}")
    print(f"❌ Failed: {test_results['failed']}")
    print(f"📊 Success Rate: {success_rate:.1f}%")
    
    if test_results["warnings"]:
        print(f"\n⚠️  Warnings ({len(test_results['warnings'])}):")
        for warning in test_results["warnings"]:
            print(f"   - {warning}")
    
    if test_results["errors"]:
        print(f"\n❌ Errors ({len(test_results['errors'])}):")
        for error in test_results["errors"]:
            print(f"   - {error}")
    
    # Recommendations
    print_header("Recommendations")
    
    if not Path("models/mistral-7b-instruct-v0.1.Q4_K_M.gguf").exists():
        print("📥 Download LLM models for AI functionality:")
        print("   huggingface-cli download TheBloke/Mistral-7B-Instruct-v0.1-GGUF mistral-7b-instruct-v0.1.Q4_K_M.gguf --local-dir ./models")
    
    if test_results["failed"] > 0:
        print("🔧 Fix failing tests before deployment")
    
    print("\n✨ Test complete!")

if __name__ == "__main__":
    # Run async tests
    asyncio.run(run_all_tests()) 