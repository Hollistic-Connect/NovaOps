"""
Tests for NovaOps Memory Sharing System
"""

import pytest
import asyncio
from datetime import datetime, timedelta
from typing import Dict, Any

from core.memory_sharing import MemorySharingSystem, MemorySource, MemoryPriority

@pytest.fixture
async def memory_system():
    """Create a memory system instance for testing"""
    system = MemorySharingSystem()
    yield system
    # Cleanup
    await system._save_memories()

@pytest.mark.asyncio
async def test_module_registration(memory_system):
    """Test module registration and state tracking"""
    # Register a test module
    await memory_system.register_module("test_module")
    
    # Verify module was registered
    assert "test_module" in memory_system.module_locks
    assert "test_module" in memory_system.module_states
    assert "test_module" in memory_system.sync_queues
    assert "test_module" in memory_system.state_versions
    assert memory_system.state_versions["test_module"] == 0

@pytest.mark.asyncio
async def test_state_updates(memory_system):
    """Test state updates and version control"""
    # Register module
    await memory_system.register_module("test_module")
    
    # Update state
    test_state = {"key": "value"}
    await memory_system.update_module_state("test_module", test_state)
    
    # Verify state was updated
    current_state = await memory_system.get_module_state("test_module")
    assert current_state == test_state
    assert memory_system.state_versions["test_module"] == 1

@pytest.mark.asyncio
async def test_conflict_resolution(memory_system):
    """Test conflict resolution in state updates"""
    # Register module with custom conflict handler
    async def conflict_handler(current_state, new_state, current_version, new_version):
        # Merge states
        merged = current_state.copy()
        merged.update(new_state)
        return merged
    
    await memory_system.register_module("test_module", conflict_handler)
    
    # Create initial state
    initial_state = {"key1": "value1"}
    await memory_system.update_module_state("test_module", initial_state)
    
    # Try to update with older version
    new_state = {"key2": "value2"}
    await memory_system.update_module_state("test_module", new_state, version=0)
    
    # Verify states were merged
    current_state = await memory_system.get_module_state("test_module")
    assert current_state == {"key1": "value1", "key2": "value2"}

@pytest.mark.asyncio
async def test_real_time_sync(memory_system):
    """Test real-time state synchronization"""
    # Register module
    await memory_system.register_module("test_module")
    
    # Create a list to store sync events
    sync_events = []
    
    # Add event listener
    def sync_listener(event_data):
        sync_events.append(event_data)
    
    memory_system._add_event_listener("module_state_change.test_module", sync_listener)
    
    # Update state multiple times
    states = [
        {"counter": 1},
        {"counter": 2},
        {"counter": 3}
    ]
    
    for state in states:
        await memory_system.update_module_state("test_module", state)
        # Wait for sync
        await asyncio.sleep(0.2)
    
    # Verify all states were synced
    assert len(sync_events) == len(states)
    assert sync_events[-1]["new_state"]["counter"] == 3

@pytest.mark.asyncio
async def test_memory_persistence(memory_system):
    """Test memory persistence and loading"""
    # Store some test data
    test_data = {
        "key1": {"value": "test1", "priority": "high"},
        "key2": {"value": "test2", "priority": "medium"}
    }
    
    for key, data in test_data.items():
        memory_system.store(
            key=key,
            value=data["value"],
            source=MemorySource.SYSTEM,
            priority=MemoryPriority[data["priority"].upper()],
            tags=["test"]
        )
    
    # Save memories
    await memory_system._save_memories()
    
    # Create new instance and verify data was loaded
    new_system = MemorySharingSystem()
    for key, data in test_data.items():
        value = new_system.retrieve(key)
        assert value == data["value"]

@pytest.mark.asyncio
async def test_memory_cleanup(memory_system):
    """Test memory cleanup and maintenance"""
    # Store some test data with TTL
    memory_system.store(
        key="temp_key",
        value="temp_value",
        source=MemorySource.SYSTEM,
        priority=MemoryPriority.LOW,
        ttl_seconds=1  # Very short TTL
    )
    
    # Verify data exists
    assert memory_system.retrieve("temp_key") == "temp_value"
    
    # Wait for TTL to expire
    await asyncio.sleep(1.1)
    
    # Run maintenance
    await memory_system._perform_maintenance()
    
    # Verify data was cleaned up
    assert memory_system.retrieve("temp_key") is None

@pytest.mark.asyncio
async def test_memory_indexing(memory_system):
    """Test memory indexing and retrieval"""
    # Store data with tags
    memory_system.store(
        key="test_key",
        value="test_value",
        source=MemorySource.SYSTEM,
        priority=MemoryPriority.MEDIUM,
        tags=["tag1", "tag2"]
    )
    
    # Verify tag indexing
    assert "test_key" in memory_system.key_by_tag["tag1"]
    assert "test_key" in memory_system.key_by_tag["tag2"]
    
    # Verify source indexing
    assert "test_key" in memory_system.key_by_source[MemorySource.SYSTEM]

@pytest.mark.asyncio
async def test_error_handling(memory_system):
    """Test error handling in memory operations"""
    # Test invalid state update
    with pytest.raises(Exception):
        await memory_system.update_module_state("nonexistent_module", {"key": "value"})
    
    # Test invalid memory retrieval
    assert memory_system.retrieve("nonexistent_key") is None
    
    # Test invalid tag operations
    assert "nonexistent_tag" not in memory_system.key_by_tag 