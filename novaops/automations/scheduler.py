"""
NovaOps Automation Scheduler

Handles scheduling and execution of automated tasks.
"""

import os
import sys
import logging
import asyncio
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, Callable, Coroutine
from pathlib import Path

# Configure logging
logger = logging.getLogger("novaops.automations.scheduler")

class Scheduler:
    """Automation task scheduler"""
    
    def __init__(self):
        """Initialize the scheduler"""
        self.tasks: Dict[str, Dict[str, Any]] = {}
        self.running = False
        self._task: Optional[asyncio.Task] = None
        logger.info("Scheduler initialized")
    
    def add_task(
        self,
        name: str,
        func: Callable[..., Coroutine],
        interval: int,
        args: tuple = (),
        kwargs: dict = None
    ) -> bool:
        """Add a task to the scheduler
        
        Args:
            name: Task name
            func: Async function to run
            interval: Run interval in seconds
            args: Function arguments
            kwargs: Function keyword arguments
            
        Returns:
            bool: True if task was added
        """
        try:
            self.tasks[name] = {
                "func": func,
                "interval": interval,
                "last_run": None,
                "args": args,
                "kwargs": kwargs or {},
                "errors": 0
            }
            logger.info(f"Added task: {name}")
            return True
        except Exception as e:
            logger.error(f"Failed to add task {name}: {e}")
            return False
    
    def remove_task(self, name: str) -> bool:
        """Remove a task from the scheduler
        
        Args:
            name: Task name to remove
            
        Returns:
            bool: True if task was removed
        """
        try:
            if name in self.tasks:
                del self.tasks[name]
                logger.info(f"Removed task: {name}")
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to remove task {name}: {e}")
            return False
    
    async def _run_task(self, name: str, task: Dict[str, Any]):
        """Run a scheduled task
        
        Args:
            name: Task name
            task: Task configuration
        """
        try:
            # Run the task
            await task["func"](*task["args"], **task["kwargs"])
            
            # Update last run time
            task["last_run"] = datetime.now()
            task["errors"] = 0
            
            logger.info(f"Task completed successfully: {name}")
            
        except Exception as e:
            task["errors"] += 1
            logger.error(f"Task {name} failed: {e}")
            
            # If too many errors, disable task
            if task["errors"] > 3:
                logger.error(f"Disabling task {name} due to too many errors")
                self.remove_task(name)
    
    async def _scheduler_loop(self):
        """Main scheduler loop"""
        while self.running:
            now = datetime.now()
            
            # Check each task
            for name, task in self.tasks.items():
                # Skip if task ran recently
                if task["last_run"]:
                    elapsed = (now - task["last_run"]).total_seconds()
                    if elapsed < task["interval"]:
                        continue
                
                # Run task
                await self._run_task(name, task)
            
            # Sleep briefly
            await asyncio.sleep(1)
    
    def start(self):
        """Start the scheduler"""
        if self.running:
            return
        
        self.running = True
        self._task = asyncio.create_task(self._scheduler_loop())
        logger.info("Scheduler started")
    
    def stop(self):
        """Stop the scheduler"""
        if not self.running:
            return
        
        self.running = False
        if self._task:
            self._task.cancel()
        logger.info("Scheduler stopped")
    
    def get_status(self) -> Dict[str, Any]:
        """Get scheduler status
        
        Returns:
            Status information dictionary
        """
        return {
            "running": self.running,
            "tasks": len(self.tasks),
            "task_names": list(self.tasks.keys())
        }

# Create default scheduler instance
scheduler_instance = Scheduler()

# Export key components
__all__ = [
    'Scheduler',
    'scheduler_instance'
] 