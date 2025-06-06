#!/usr/bin/env python3
"""
Minimal Discord Bot Test
Tests if the token works with a basic nextcord setup
"""

import nextcord
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

print("=== MINIMAL DISCORD BOT TEST ===")
print(f"Token loaded: {'Yes' if os.getenv('DISCORD_TOKEN') else 'No'}")

# Create simple client
intents = nextcord.Intents.default()
intents.message_content = True

client = nextcord.Client(intents=intents)

@client.event
async def on_ready():
    print(f"✅ SUCCESS: {client.user} connected to Discord!")
    print(f"📡 Connected to {len(client.guilds)} servers")
    await client.close()

@client.event
async def on_error(event, *args, **kwargs):
    print(f"❌ Error in {event}: {args}")

# Run the test
try:
    print("🔄 Attempting to connect...")
    client.run(os.getenv('DISCORD_TOKEN'))
    print("✅ Test completed successfully!")
except Exception as e:
    print(f"❌ Connection failed: {e}")
    print("\nThis suggests:")
    print("1. Token is invalid/expired")
    print("2. Application is not a proper Bot")
    print("3. Missing required intents")

"""
Simple test suite for NovaOps core functionality
"""

import os
import asyncio
import pytest
from datetime import datetime, timedelta
from pathlib import Path

# Add project root to path for imports
import sys
sys.path.append(str(Path(__file__).parent))

from core.brain import get_novaops_brain
from core.task_manager import get_task_manager, TaskStatus, TaskPriority
from core.diagnostics_engine import get_diagnostics_engine
from core.legal_tracker import get_legal_tracker
from core.finance_controller import get_finance_controller

@pytest.fixture
async def brain():
    """Get NovaOps brain instance"""
    return await get_novaops_brain()

@pytest.fixture
async def task_manager():
    """Get task manager instance"""
    return await get_task_manager()

@pytest.fixture
async def diagnostics():
    """Get diagnostics engine instance"""
    return await get_diagnostics_engine()

@pytest.fixture
async def legal():
    """Get legal tracker instance"""
    return await get_legal_tracker()

@pytest.fixture
async def finance():
    """Get finance controller instance"""
    return await get_finance_controller()

@pytest.mark.asyncio
async def test_brain_initialization(brain):
    """Test brain initialization"""
    assert brain is not None
    assert brain.modules is not None
    assert len(brain.modules) > 0
    assert brain.command_routes is not None

@pytest.mark.asyncio
async def test_task_creation(task_manager):
    """Test task creation and retrieval"""
    # Create task
    task = await task_manager.create_task(
        title="Test Task",
        description="This is a test task",
        priority=TaskPriority.HIGH
    )
    
    assert task is not None
    assert task.title == "Test Task"
    assert task.priority == TaskPriority.HIGH
    
    # Retrieve task
    retrieved = await task_manager.get_task(task.id)
    assert retrieved is not None
    assert retrieved.id == task.id
    
    # Update task
    updated = await task_manager.update_task(
        task.id,
        status=TaskStatus.IN_PROGRESS
    )
    assert updated.status == TaskStatus.IN_PROGRESS
    
    # Delete task
    deleted = await task_manager.delete_task(task.id)
    assert deleted is True

@pytest.mark.asyncio
async def test_brain_commands(brain):
    """Test brain command execution"""
    # Task command
    result = await brain.execute_command('task.stats')
    assert result['success'] is True
    assert 'result' in result
    
    # Health command
    result = await brain.execute_command('health.check')
    assert result['success'] is True
    assert 'result' in result
    
    # Finance command
    result = await brain.execute_command('finance.balance')
    assert result['success'] is True
    assert 'result' in result

@pytest.mark.asyncio
async def test_diagnostics(diagnostics):
    """Test diagnostics engine"""
    # Perform health check
    health = await diagnostics.perform_health_check()
    assert health is not None
    
    # Get metrics
    metrics = await diagnostics.get_recent_metrics()
    assert metrics is not None
    
    # Generate report
    report = await diagnostics.generate_health_report()
    assert report is not None

@pytest.mark.asyncio
async def test_legal_compliance(legal):
    """Test legal tracker"""
    # Check compliance
    status = await legal.check_compliance_status()
    assert status is not None
    
    # Get alerts
    alerts = await legal.generate_compliance_alerts()
    assert isinstance(alerts, list)

@pytest.mark.asyncio
async def test_finance_operations(finance):
    """Test finance controller"""
    # Get balance
    balance = await finance.get_total_balance()
    assert isinstance(balance, (int, float))
    
    # Generate report
    report = await finance.generate_financial_report()
    assert report is not None
    
    # Analyze cash flow
    cashflow = await finance.analyze_cash_flow(days=30)
    assert cashflow is not None

@pytest.mark.asyncio
async def test_brain_automation(brain):
    """Test brain automation"""
    # Start automation
    await brain.start_automation_scheduler()
    assert brain.running is True
    assert brain.scheduler_task is not None
    
    # Wait briefly
    await asyncio.sleep(2)
    
    # Stop automation
    await brain.stop_automation_scheduler()
    assert brain.running is False
    assert brain.scheduler_task is None

@pytest.mark.asyncio
async def test_system_integration(brain, task_manager):
    """Test system integration"""
    # Create task through brain
    result = await brain.execute_command('task.create', {
        'title': 'Integration Test',
        'description': 'Testing system integration',
        'priority': 'high'
    })
    assert result['success'] is True
    task_id = result['result'].id
    
    # Verify task exists
    task = await task_manager.get_task(task_id)
    assert task is not None
    assert task.title == 'Integration Test'
    
    # Update through brain
    result = await brain.execute_command('task.update', {
        'task_id': task_id,
        'status': 'in_progress'
    })
    assert result['success'] is True
    
    # Verify update
    task = await task_manager.get_task(task_id)
    assert task.status == TaskStatus.IN_PROGRESS
    
    # Cleanup
    await task_manager.delete_task(task_id)

if __name__ == '__main__':
    pytest.main([__file__]) 