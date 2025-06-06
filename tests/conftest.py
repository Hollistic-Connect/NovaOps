"""
NovaOps Test Configuration
"""

import pytest
import asyncio
from typing import Generator, AsyncGenerator
from pathlib import Path
from discord_bot.utils.permissions import CommandCategory

@pytest.fixture(scope="session")
def event_loop() -> Generator[asyncio.AbstractEventLoop, None, None]:
    """Create an event loop for the test session"""
    policy = asyncio.get_event_loop_policy()
    loop = policy.new_event_loop()
    yield loop
    loop.close()

@pytest.fixture(scope="function")
async def circuit_breaker() -> AsyncGenerator[object, None]:
    """Create a circuit breaker instance for testing"""
    from core.circuit_breaker import CircuitBreaker, _circuit_breakers
    _circuit_breakers.clear()
    breaker = CircuitBreaker(
        name="test_breaker",
        failure_threshold=3,
        reset_timeout=1,  # Short timeout for testing
        half_open_timeout=1,
        success_threshold=2
    )
    breaker._state_lock = asyncio.Lock()  # Ensure lock uses the test event loop
    yield breaker
    _circuit_breakers.clear()

@pytest.fixture(scope="function")
async def clean_circuit_breakers() -> AsyncGenerator[None, None]:
    """Clean up circuit breakers between tests"""
    from core.circuit_breaker import _circuit_breakers
    _circuit_breakers.clear()
    yield
    _circuit_breakers.clear()

@pytest.fixture(scope="function")
async def clean_database() -> AsyncGenerator[None, None]:
    """Clean up database between tests"""
    from core.database import get_database
    db = get_database()
    # Create data directory if it doesn't exist
    Path("data").mkdir(parents=True, exist_ok=True)
    # Clear all collections
    for collection in db.collections:
        await db.delete(collection, {})
    yield db

@pytest.fixture(scope="function")
async def clean_memory_system() -> AsyncGenerator[None, None]:
    """Clean up memory system between tests"""
    from core.memory_sharing import MemorySharingSystem
    system = MemorySharingSystem()
    await system._init_storage()
    yield system
    await system._cleanup()

@pytest.fixture(scope="function")
async def diagnostics() -> AsyncGenerator[object, None]:
    """Create diagnostics engine for testing"""
    from core.diagnostics_engine import DiagnosticsEngine
    engine = DiagnosticsEngine()
    await engine._init_storage()
    engine.components = {}  # Initialize components dict
    engine.thresholds = {
        'connection_failure_threshold': 3,
        'memory_leak_threshold': 90,
        'cpu_usage_threshold': 80,
        'error_rate_threshold': 0.1
    }
    yield engine
    await engine._cleanup()

@pytest.fixture(scope="function")
async def memory_system() -> AsyncGenerator[object, None]:
    """Create memory system for testing"""
    from core.memory_sharing import MemorySharingSystem
    from core.memory_sharing import MemorySource, MemoryPriority
    system = MemorySharingSystem()
    await system._init_storage()
    
    # Initialize required attributes
    system._modules = {}
    system._module_states = {}
    system._event_listeners = {}
    system._memory_store = {}
    
    # Add test module
    await system.register_module("test_module")
    
    # Add test memory
    system.store(
        key="test_key",
        value="test_value",
        source=MemorySource.SYSTEM,
        priority=MemoryPriority.MEDIUM,
        tags=["test"]
    )
    
    yield system
    await system._cleanup()

@pytest.fixture(scope="function")
def permission_manager():
    """Create permission manager for testing"""
    from discord_bot.utils.permissions import PermissionManager
    manager = PermissionManager()
    # Set up default permissions
    manager.default_permissions = {
        CommandCategory.ADMIN: {"manage_server", "manage_roles", "manage_channels"},
        CommandCategory.MODERATOR: {"manage_messages", "kick_members"},
        CommandCategory.MEMBER: {"send_messages", "read_messages"}
    }
    return manager

@pytest.fixture(scope="function")
def mock_member():
    """Create mock Discord member for testing"""
    from unittest.mock import Mock
    member = Mock()
    member.roles = []
    member.guild_permissions.administrator = False
    return member

@pytest.fixture(scope="function")
def mock_guild():
    """Create mock Discord guild for testing"""
    from unittest.mock import Mock
    guild = Mock()
    guild.roles = []
    return guild

@pytest.fixture(scope="session", autouse=True)
def configure_asyncio_event_loop():
    """Configure asyncio to use the same event loop policy for all tests"""
    policy = asyncio.get_event_loop_policy()
    policy.set_event_loop(policy.new_event_loop())
    return policy 