import asyncio
import logging
from typing import Optional, List, Dict, Any
from core.task_manager import get_task_manager as _get_tm_async, TaskStatus, TaskError, TaskPriority

# Configure logging
logger = logging.getLogger('novaops.task_manager')

_tm = None
_lock = asyncio.Lock()
_init_error: Optional[Exception] = None

async def _ensure() -> bool:
    """Initialize task manager with proper locking and error handling"""
    global _tm, _init_error
    try:
        async with _lock:
            if _tm is None and not _init_error:
                try:
                    _tm = await _get_tm_async()
                    return True
                except Exception as e:
                    _init_error = e
                    logger.error(f"Failed to initialize task manager: {e}")
                    return False
            return _tm is not None
    except Exception as e:
        logger.error(f"Error in task manager initialization: {e}")
        return False

def _run(coro):
    """Run coroutine safely in any context"""
    try:
        # Check if we're in an event loop
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            loop = None

        if loop and loop.is_running():
            # We're in an async context
            return asyncio.create_task(coro)
        else:
            # We're in a sync context
            try:
                # Create new event loop if needed
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                return loop.run_until_complete(coro)
            finally:
                if loop:
                    loop.close()
    except Exception as e:
        logger.error(f"Error running coroutine: {e}")
        raise TaskError(f"Task operation failed: {e}")

# Public synchronous helpers

def get_task_manager():
    """Return task manager synchronously with error handling."""
    if _init_error:
        raise TaskError(f"Task manager initialization failed: {_init_error}")
    if not _run(_ensure()):
        raise TaskError("Failed to initialize task manager")
    if not _tm:
        raise TaskError("Task manager not initialized")
    return _tm

async def _handle_task_operation(operation):
    """Handle task operations with error recovery"""
    try:
        if not await _ensure():
            raise TaskError("Task manager not available")
        return await operation()
    except Exception as e:
        logger.error(f"Task operation failed: {e}")
        raise TaskError(f"Task operation failed: {e}")

def find_tasks(limit=50, **kwargs) -> List[Dict[str, Any]]:
    """Find tasks with error handling"""
    try:
        tm = get_task_manager()
        return _run(_handle_task_operation(
            lambda: tm.find_tasks(limit=limit, **kwargs)
        ))
    except Exception as e:
        logger.error(f"Error finding tasks: {e}")
        return []

def get_pending_tasks() -> List[Dict[str, Any]]:
    """Get pending tasks with error handling"""
    try:
        tm = get_task_manager()
        return _run(_handle_task_operation(
            lambda: tm.get_pending_tasks()
        ))
    except Exception as e:
        logger.error(f"Error getting pending tasks: {e}")
        return []

def get_overdue_tasks() -> List[Dict[str, Any]]:
    """Get overdue tasks with error handling"""
    try:
        tm = get_task_manager()
        return _run(_handle_task_operation(
            lambda: tm.get_overdue_tasks()
        ))
    except Exception as e:
        logger.error(f"Error getting overdue tasks: {e}")
        return []

def get_due_soon_tasks(days=3) -> List[Dict[str, Any]]:
    """Get tasks due soon with error handling"""
    try:
        tm = get_task_manager()
        return _run(_handle_task_operation(
            lambda: tm.get_due_soon_tasks(days=days)
        ))
    except Exception as e:
        logger.error(f"Error getting due soon tasks: {e}")
        return []

__all__ = ["get_task_manager", "find_tasks", "get_pending_tasks", "get_overdue_tasks", "get_due_soon_tasks", "TaskStatus", "TaskError"] 