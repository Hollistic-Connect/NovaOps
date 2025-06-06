"""
NovaOps Circuit Breaker System
Provides circuit breaker pattern implementation for critical operations
"""

import logging
import asyncio
from datetime import datetime, timedelta
from enum import Enum
from typing import Dict, Any, Optional, Callable, Awaitable, TypeVar, Union, Type
from functools import wraps

# Configure logging
logger = logging.getLogger('novaops.circuit_breaker')

T = TypeVar('T')

class CircuitState(Enum):
    """Circuit breaker states"""
    CLOSED = "closed"      # Normal operation
    OPEN = "open"         # Failing, not allowing operations
    HALF_OPEN = "half_open"  # Testing if system has recovered

class CircuitBreakerException(Exception):
    """Exception raised when circuit breaker prevents operation"""
    pass

class CircuitBreaker:
    """Circuit breaker implementation for critical operations"""
    
    def __init__(
        self,
        name: str,
        failure_threshold: int = 5,
        reset_timeout: int = 60,
        half_open_timeout: int = 30,
        success_threshold: int = 2,
        excluded_exceptions: Optional[tuple] = None
    ):
        """Initialize circuit breaker
        
        Args:
            name: Name of the circuit breaker
            failure_threshold: Number of failures before opening circuit
            reset_timeout: Seconds to wait before attempting reset (half-open)
            half_open_timeout: Seconds to wait in half-open before closing
            success_threshold: Number of successes needed to close circuit
            excluded_exceptions: Exceptions that don't count as failures
        """
        if not name:
            raise ValueError("Circuit breaker name cannot be empty")
        if failure_threshold < 1:
            raise ValueError("Failure threshold must be at least 1")
        if reset_timeout < 0:
            raise ValueError("Reset timeout cannot be negative")
        if half_open_timeout < 0:
            raise ValueError("Half-open timeout cannot be negative")
        if success_threshold < 1:
            raise ValueError("Success threshold must be at least 1")
            
        self.name = name
        self.failure_threshold = failure_threshold
        self.reset_timeout = reset_timeout
        self.half_open_timeout = half_open_timeout
        self.success_threshold = success_threshold
        self.excluded_exceptions = excluded_exceptions or ()
        
        # State
        self._state = CircuitState.CLOSED
        self.failure_count = 0
        self.success_count = 0
        self.last_failure_time = None
        self.last_state_change = datetime.now()
        
        # Create lock using current event loop
        self._state_lock = asyncio.Lock()
        
        # Metrics
        self.metrics = {
            'total_failures': 0,
            'total_successes': 0,
            'total_state_changes': 0,
            'last_failure': None,
            'last_success': None,
            'current_state': self.state.value,
            'uptime_percentage': 100.0
        }
        
        logger.info(f"Circuit breaker '{name}' initialized")
    
    @property
    def state(self) -> CircuitState:
        """Get current circuit state"""
        return self._state
    
    @state.setter
    def state(self, value: Union[CircuitState, str]) -> None:
        """Set circuit state with validation"""
        if isinstance(value, str):
            try:
                value = CircuitState(value)
            except ValueError:
                raise ValueError(f"Invalid circuit state: {value}")
        elif not isinstance(value, CircuitState):
            raise ValueError(f"Invalid circuit state type: {type(value)}")
        self._state = value
    
    async def _update_state(self, new_state: CircuitState) -> None:
        """Update circuit state with proper locking"""
        if not isinstance(new_state, CircuitState):
            raise ValueError(f"Invalid state type: {type(new_state)}")
            
        async with self._state_lock:
            if new_state != self.state:
                old_state = self.state
                self.state = new_state
                self.last_state_change = datetime.now()
                self.metrics['total_state_changes'] += 1
                self.metrics['current_state'] = new_state.value
                
                # Calculate uptime percentage
                total_time = (datetime.now() - self.last_state_change).total_seconds()
                if total_time > 0:
                    uptime = total_time - sum(1 for s in [CircuitState.OPEN, CircuitState.HALF_OPEN] 
                                           if s == self.state)
                    self.metrics['uptime_percentage'] = (uptime / total_time) * 100
                
                logger.info(f"Circuit breaker '{self.name}' state changed: {old_state.value} -> {new_state.value}")
    
    async def record_failure(self, exc: Optional[Exception] = None) -> None:
        """Record an operation failure"""
        if exc and isinstance(exc, self.excluded_exceptions):
            return
            
        async with self._state_lock:
            self.failure_count += 1
            self.success_count = 0
            self.last_failure_time = datetime.now()
            self.metrics['total_failures'] += 1
            self.metrics['last_failure'] = self.last_failure_time.isoformat()
            
            if self.state == CircuitState.CLOSED and self.failure_count >= self.failure_threshold:
                await self._update_state(CircuitState.OPEN)
            elif self.state == CircuitState.HALF_OPEN:
                await self._update_state(CircuitState.OPEN)
    
    async def record_success(self) -> None:
        """Record an operation success"""
        async with self._state_lock:
            self.failure_count = 0
            self.metrics['total_successes'] += 1
            self.metrics['last_success'] = datetime.now().isoformat()
            
            if self.state == CircuitState.HALF_OPEN:
                self.success_count += 1
                if self.success_count >= self.success_threshold:
                    await self._update_state(CircuitState.CLOSED)
    
    async def check_state(self) -> None:
        """Check and potentially update circuit state"""
        async with self._state_lock:
            now = datetime.now()
            
            if self.state == CircuitState.OPEN:
                # Check if we should try half-open
                if self.last_failure_time and \
                   (now - self.last_failure_time).total_seconds() >= self.reset_timeout:
                    await self._update_state(CircuitState.HALF_OPEN)
                    self.success_count = 0
            
            elif self.state == CircuitState.HALF_OPEN:
                # Check if we've been in half-open too long
                if (now - self.last_state_change).total_seconds() >= self.half_open_timeout:
                    if self.success_count >= self.success_threshold:
                        await self._update_state(CircuitState.CLOSED)
                    else:
                        await self._update_state(CircuitState.OPEN)
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get circuit breaker metrics"""
        return {
            'name': self.name,
            'state': self.state.value,
            'failure_count': self.failure_count,
            'success_count': self.success_count,
            'last_failure': self.last_failure_time.isoformat() if self.last_failure_time else None,
            'last_state_change': self.last_state_change.isoformat(),
            **self.metrics
        }

def circuit_breaker(
    name: str,
    failure_threshold: int = 5,
    reset_timeout: int = 60,
    half_open_timeout: int = 30,
    success_threshold: int = 2,
    excluded_exceptions: Optional[tuple] = None
) -> Callable:
    """Decorator to apply circuit breaker to a function
    
    Example:
        @circuit_breaker("database_operations", failure_threshold=3)
        async def database_query():
            ...
    """
    breaker = CircuitBreaker(
        name=name,
        failure_threshold=failure_threshold,
        reset_timeout=reset_timeout,
        half_open_timeout=half_open_timeout,
        success_threshold=success_threshold,
        excluded_exceptions=excluded_exceptions
    )
    register_circuit_breaker(breaker)
    
    def decorator(func: Callable[..., Awaitable[T]]) -> Callable[..., Awaitable[T]]:
        @wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> T:
            await breaker.check_state()
            
            if breaker.state == CircuitState.OPEN:
                raise CircuitBreakerException(
                    f"Circuit breaker '{name}' is OPEN - operation prevented"
                )
            
            try:
                result = await func(*args, **kwargs)
                await breaker.record_success()
                return result
            except Exception as e:
                await breaker.record_failure(e)
                raise
        
        # Attach breaker instance to wrapper for inspection
        wrapper.circuit_breaker = breaker
        return wrapper
    
    return decorator

# Global registry of circuit breakers
_circuit_breakers: Dict[str, CircuitBreaker] = {}

def get_circuit_breaker(name: str) -> Optional[CircuitBreaker]:
    """Get a registered circuit breaker by name"""
    return _circuit_breakers.get(name)

def register_circuit_breaker(breaker: CircuitBreaker) -> None:
    """Register a circuit breaker in the global registry"""
    if not isinstance(breaker, CircuitBreaker):
        raise ValueError(f"Expected CircuitBreaker instance, got {type(breaker)}")
    _circuit_breakers[breaker.name] = breaker

def get_all_circuit_breakers() -> Dict[str, CircuitBreaker]:
    """Get all registered circuit breakers"""
    return _circuit_breakers.copy() 