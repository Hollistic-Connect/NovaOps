"""
Tests for NovaOps Circuit Breaker System
"""

import pytest
import asyncio
from datetime import datetime, timedelta

from core.circuit_breaker import (
    CircuitBreaker,
    CircuitState,
    CircuitBreakerException,
    get_circuit_breaker,
    register_circuit_breaker
)

@pytest.fixture
async def circuit_breaker(clean_circuit_breakers):
    """Create a circuit breaker instance for testing"""
    breaker = CircuitBreaker(
        name="test_breaker",
        failure_threshold=3,
        reset_timeout=1,  # Short timeout for testing
        half_open_timeout=1,
        success_threshold=2
    )
    breaker._state_lock = asyncio.Lock()  # Ensure lock uses the test event loop
    return breaker

@pytest.mark.asyncio
async def test_initial_state(circuit_breaker):
    """Test initial circuit breaker state"""
    breaker = await circuit_breaker
    assert breaker.state == CircuitState.CLOSED
    assert breaker.failure_count == 0
    assert breaker.success_count == 0
    assert breaker.last_failure_time is None

@pytest.mark.asyncio
async def test_failure_threshold(circuit_breaker):
    """Test circuit opens after failure threshold"""
    breaker = await circuit_breaker
    # Record failures up to threshold
    for _ in range(breaker.failure_threshold):
        await breaker.record_failure()
    
    # Circuit should be open
    assert breaker.state == CircuitState.OPEN
    assert breaker.failure_count == breaker.failure_threshold

@pytest.mark.asyncio
async def test_reset_timeout(circuit_breaker):
    """Test circuit moves to half-open after reset timeout"""
    breaker = await circuit_breaker
    # Open the circuit
    for _ in range(breaker.failure_threshold):
        await breaker.record_failure()
    
    # Wait for reset timeout
    await asyncio.sleep(breaker.reset_timeout + 0.1)
    
    # Check state
    await breaker.check_state()
    assert breaker.state == CircuitState.HALF_OPEN

@pytest.mark.asyncio
async def test_success_threshold(circuit_breaker):
    """Test circuit closes after success threshold"""
    breaker = await circuit_breaker
    # Put circuit in half-open state
    for _ in range(breaker.failure_threshold):
        await breaker.record_failure()
    await asyncio.sleep(breaker.reset_timeout + 0.1)
    await breaker.check_state()
    
    # Record successes
    for _ in range(breaker.success_threshold):
        await breaker.record_success()
        await breaker.check_state()
    
    # Circuit should be closed
    assert breaker.state == CircuitState.CLOSED

@pytest.mark.asyncio
async def test_excluded_exceptions(circuit_breaker):
    """Test excluded exceptions don't count as failures"""
    breaker = await circuit_breaker
    class TestException(Exception):
        pass
    
    # Create breaker with excluded exception
    breaker = CircuitBreaker(
        name="test_excluded",
        failure_threshold=2,
        excluded_exceptions=(TestException,)
    )
    breaker._state_lock = asyncio.Lock()  # Ensure lock uses the test event loop
    
    # Record excluded exception
    await breaker.record_failure(TestException())
    assert breaker.failure_count == 0
    assert breaker.state == CircuitState.CLOSED

@pytest.mark.asyncio
async def test_decorator(clean_circuit_breakers):
    """Test circuit breaker decorator"""
    # Create a test function
    @circuit_breaker(
        name="test_func",
        failure_threshold=2,
        reset_timeout=1
    )
    async def test_func():
        raise Exception("Test failure")
    
    # Call function until circuit opens
    with pytest.raises(Exception):
        await test_func()
    with pytest.raises(Exception):
        await test_func()
    
    # Circuit should be open
    with pytest.raises(CircuitBreakerException):
        await test_func()

@pytest.mark.asyncio
async def test_metrics(circuit_breaker):
    """Test circuit breaker metrics"""
    breaker = await circuit_breaker
    # Record some activity
    await breaker.record_success()
    await breaker.record_failure()
    
    # Get metrics
    metrics = breaker.get_metrics()
    
    # Verify metrics
    assert metrics['name'] == "test_breaker"
    assert metrics['state'] == CircuitState.CLOSED.value
    assert metrics['failure_count'] == 1
    assert metrics['success_count'] == 0
    assert metrics['total_failures'] == 1
    assert metrics['total_successes'] == 1

@pytest.mark.asyncio
async def test_global_registry(clean_circuit_breakers):
    """Test global circuit breaker registry"""
    # Create and register a breaker
    breaker = CircuitBreaker(name="test_registry")
    breaker._state_lock = asyncio.Lock()  # Ensure lock uses the test event loop
    register_circuit_breaker(breaker)
    
    # Retrieve breaker
    retrieved = get_circuit_breaker("test_registry")
    assert retrieved is breaker

@pytest.mark.asyncio
async def test_concurrent_operations(circuit_breaker):
    """Test concurrent operations on circuit breaker"""
    breaker = await circuit_breaker
    # Create concurrent tasks
    async def test_task(success: bool):
        if success:
            await breaker.record_success()
        else:
            await breaker.record_failure()
    
    # Run multiple tasks concurrently
    tasks = [
        asyncio.create_task(test_task(i % 2 == 0))
        for i in range(10)
    ]
    
    # Wait for all tasks
    await asyncio.gather(*tasks)
    
    # Verify state is consistent
    metrics = breaker.get_metrics()
    assert metrics['total_successes'] + metrics['total_failures'] == 10

@pytest.mark.asyncio
async def test_state_transitions(circuit_breaker):
    """Test all possible state transitions"""
    breaker = await circuit_breaker
    # CLOSED -> OPEN
    for _ in range(breaker.failure_threshold):
        await breaker.record_failure()
    assert breaker.state == CircuitState.OPEN
    
    # OPEN -> HALF_OPEN
    await asyncio.sleep(breaker.reset_timeout + 0.1)
    await breaker.check_state()
    assert breaker.state == CircuitState.HALF_OPEN
    
    # HALF_OPEN -> CLOSED
    for _ in range(breaker.success_threshold):
        await breaker.record_success()
        await breaker.check_state()
    assert breaker.state == CircuitState.CLOSED
    
    # HALF_OPEN -> OPEN
    await breaker.record_failure()
    assert breaker.state == CircuitState.OPEN

@pytest.mark.asyncio
async def test_error_handling(circuit_breaker):
    """Test error handling in circuit breaker"""
    breaker = await circuit_breaker
    # Test invalid state transition
    with pytest.raises(ValueError):
        breaker.state = "invalid_state"
    
    # Test invalid thresholds
    with pytest.raises(ValueError):
        CircuitBreaker(
            name="test",
            failure_threshold=-1
        )
    
    # Test missing name
    with pytest.raises(ValueError):
        CircuitBreaker(
            name="",
            failure_threshold=3
        ) 