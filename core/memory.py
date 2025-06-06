"""
NovaOps Memory System

This module manages the memory and state tracking for NovaOps.
It stores logs, activity history, system state, and other persistent data.
"""

import os
import json
import logging
import asyncio
import aiofiles
import shutil
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, Any, List, Optional, Union

# Configure logging
logger = logging.getLogger('novaops.core.memory')

class MemoryError(Exception):
    """Base exception for memory system errors"""
    pass

class Memory:
    """Manages NovaOps memory and state tracking"""
    
    def __init__(self):
        """Initialize the memory system"""
        # Set up directory structure
        self.memory_dir = Path(__file__).parent.parent / "memory"
        self.logs_dir = self.memory_dir / "logs"
        self.state_dir = self.memory_dir / "state"
        self.insights_dir = self.memory_dir / "insights"
        self.snapshots_dir = self.memory_dir / "snapshots"
        self.backup_dir = self.memory_dir / "backups"
        
        # Create directories if they don't exist
        for directory in [self.memory_dir, self.logs_dir, self.state_dir, 
                         self.insights_dir, self.snapshots_dir, self.backup_dir]:
            directory.mkdir(parents=True, exist_ok=True)
        
        # System state file
        self.system_state_file = self.state_dir / "system_state.json"
        
        # Locks for async safety
        self._state_lock = asyncio.Lock()
        self._log_lock = asyncio.Lock()
        self._insight_lock = asyncio.Lock()
        self._snapshot_lock = asyncio.Lock()
        
        # Load or initialize system state
        self.system_state = {}
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        loop.run_until_complete(self._load_system_state())
        
        # Start cleanup task
        self._cleanup_task = None
        self._start_cleanup_task()
        
        logger.info("Memory system initialized")
    
    def _start_cleanup_task(self):
        """Start the cleanup task safely"""
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        
        if loop.is_running():
            self._cleanup_task = asyncio.create_task(self._periodic_cleanup())
        else:
            import threading
            def run_cleanup_loop():
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                loop.run_until_complete(self._periodic_cleanup())
            
            cleanup_thread = threading.Thread(target=run_cleanup_loop, daemon=True)
            cleanup_thread.start()
    
    async def _periodic_cleanup(self):
        """Periodic cleanup task"""
        while True:
            try:
                # Perform cleanup operations
                await self._cleanup_old_logs()
                await self._cleanup_old_snapshots()
                await self._cleanup_old_backups()
                
                # Sleep for a day
                await asyncio.sleep(24 * 60 * 60)
            except Exception as e:
                logger.error(f"Error in cleanup task: {e}")
                await asyncio.sleep(60)  # Sleep for a minute on error
    
    async def _cleanup_old_logs(self):
        """Clean up old log files"""
        cutoff = datetime.now() - timedelta(days=30)
        for log_file in self.logs_dir.glob("*.log"):
            try:
                stat = log_file.stat()
                if datetime.fromtimestamp(stat.st_mtime) < cutoff:
                    log_file.unlink()
            except Exception as e:
                logger.error(f"Error cleaning up log file {log_file}: {e}")
    
    async def _cleanup_old_snapshots(self):
        """Clean up old snapshots"""
        cutoff = datetime.now() - timedelta(days=7)
        for snapshot in self.snapshots_dir.glob("*.json"):
            try:
                stat = snapshot.stat()
                if datetime.fromtimestamp(stat.st_mtime) < cutoff:
                    snapshot.unlink()
            except Exception as e:
                logger.error(f"Error cleaning up snapshot {snapshot}: {e}")
    
    async def _cleanup_old_backups(self):
        """Clean up old backups"""
        cutoff = datetime.now() - timedelta(days=90)
        for backup in self.backup_dir.glob("*.zip"):
            try:
                stat = backup.stat()
                if datetime.fromtimestamp(stat.st_mtime) < cutoff:
                    backup.unlink()
            except Exception as e:
                logger.error(f"Error cleaning up backup {backup}: {e}")
    
    async def _load_system_state(self) -> Dict[str, Any]:
        """Load system state from file"""
        try:
            if self.system_state_file.exists():
                async with aiofiles.open(self.system_state_file, 'r') as f:
                    content = await f.read()
                    self.system_state = json.loads(content)
            return self.system_state
        except Exception as e:
            logger.error(f"Error loading system state: {e}")
            return {}
    
    async def update_system_state(self, updates: Dict[str, Any]) -> Dict[str, Any]:
        """Update system state"""
        async with self._state_lock:
            self.system_state.update(updates)
            try:
                async with aiofiles.open(self.system_state_file, 'w') as f:
                    await f.write(json.dumps(self.system_state, indent=2))
            except Exception as e:
                logger.error(f"Error saving system state: {e}")
        return self.system_state
    
    async def create_system_snapshot(self, snapshot_data: Dict[str, Any]) -> str:
        """Create a snapshot of the system state"""
        async with self._snapshot_lock:
            # Generate filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            snapshot_file = self.snapshots_dir / f"snapshot_{timestamp}.json"
            
            # Combine state with snapshot data
            snapshot = {
                "timestamp": datetime.now().isoformat(),
                "system_state": self.system_state,
                "data": snapshot_data
            }
            
            # Save snapshot
            async with aiofiles.open(snapshot_file, 'w') as f:
                await f.write(json.dumps(snapshot, indent=2))
            
            logger.info(f"Created system snapshot: {snapshot_file}")
            return str(snapshot_file)
    
    async def get_latest_snapshot(self) -> Optional[Dict[str, Any]]:
        """Get the latest system snapshot"""
        async with self._snapshot_lock:
            snapshot_files = list(self.snapshots_dir.glob("snapshot_*.json"))
            
            if not snapshot_files:
                return None
                
            # Sort by modification time
            snapshot_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
            
            try:
                async with aiofiles.open(snapshot_files[0], 'r') as f:
                    content = await f.read()
                    return json.loads(content)
            except Exception as e:
                logger.error(f"Error reading snapshot {snapshot_files[0]}: {e}")
                return None

# Create a global memory instance
_memory = Memory()

# Async helper functions
async def update_system_state(updates: Dict[str, Any]) -> Dict[str, Any]:
    """Update system state using the global memory instance"""
    return await _memory.update_system_state(updates)

async def create_system_snapshot(snapshot_data: Dict[str, Any]) -> str:
    """Create a system snapshot using the global memory instance"""
    return await _memory.create_system_snapshot(snapshot_data)

async def get_latest_snapshot() -> Optional[Dict[str, Any]]:
    """Get the latest system snapshot using the global memory instance"""
    return await _memory.get_latest_snapshot()

async def get_memory_system() -> Memory:
    """Async accessor for global memory system"""
    return _memory

def get_memory_manager() -> Memory:
    """Get the global memory instance"""
    return _memory

# Compatibility alias for legacy imports
class MemoryManager(Memory):
    """Alias for backward compatibility"""
    pass 