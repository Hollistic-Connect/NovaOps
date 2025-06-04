"""
NovaOps Memory System

This module manages the memory and state tracking for NovaOps.
It stores logs, activity history, system state, and other persistent data.
"""

import os
import json
import logging
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, Any, List, Optional, Union

# Configure logging
logger = logging.getLogger('novaops.core.memory')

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
        
        # Create directories if they don't exist
        os.makedirs(self.memory_dir, exist_ok=True)
        os.makedirs(self.logs_dir, exist_ok=True)
        os.makedirs(self.state_dir, exist_ok=True)
        os.makedirs(self.insights_dir, exist_ok=True)
        os.makedirs(self.snapshots_dir, exist_ok=True)
        
        # System state file
        self.system_state_file = self.state_dir / "system_state.json"
        
        # Load or initialize system state
        self.system_state = self._load_system_state()
        
        logger.info("Memory system initialized")
    
    def _load_system_state(self) -> Dict[str, Any]:
        """Load system state from file or initialize new state"""
        if not self.system_state_file.exists():
            # Create initial state
            initial_state = {
                "startup_time": datetime.now().isoformat(),
                "last_update": datetime.now().isoformat(),
                "agents": {},
                "uptime_seconds": 0,
                "command_count": 0,
                "last_command": None,
                "system_mode": "normal",
                "logs_enabled": True,
                "insights_enabled": True
            }
            
            # Save initial state
            with open(self.system_state_file, 'w') as f:
                json.dump(initial_state, f, indent=2)
                
            return initial_state
        
        # Load existing state
        try:
            with open(self.system_state_file, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            logger.error("System state file corrupted, creating new one")
            return self._load_system_state()  # Recursively create new state
    
    def update_system_state(self, updates: Dict[str, Any]) -> Dict[str, Any]:
        """Update system state with new values
        
        Args:
            updates: Dictionary of state updates
            
        Returns:
            Updated system state
        """
        # Update system state
        self.system_state.update(updates)
        
        # Always update the last_update timestamp
        self.system_state["last_update"] = datetime.now().isoformat()
        
        # Calculate uptime
        startup_time = datetime.fromisoformat(self.system_state["startup_time"])
        self.system_state["uptime_seconds"] = (datetime.now() - startup_time).total_seconds()
        
        # Save updated state
        with open(self.system_state_file, 'w') as f:
            json.dump(self.system_state, f, indent=2)
            
        return self.system_state
    
    def get_system_state(self) -> Dict[str, Any]:
        """Get current system state
        
        Returns:
            Current system state
        """
        return self.system_state
    
    def log_activity(self, activity_type: str, details: Dict[str, Any], user_id: str = None) -> Dict[str, Any]:
        """Log an activity to the activity log
        
        Args:
            activity_type: Type of activity (e.g., "command", "task", "alert")
            details: Activity details
            user_id: ID of the user who performed the activity
            
        Returns:
            Activity log entry
        """
        # Skip if logging is disabled
        if not self.system_state.get("logs_enabled", True):
            return {}
            
        # Create activity log entry
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "type": activity_type,
            "user_id": user_id,
            "details": details
        }
        
        # Get today's date for the log file name
        today = datetime.now().strftime("%Y-%m-%d")
        log_file = self.logs_dir / f"activity_{today}.jsonl"
        
        # Append to log file
        with open(log_file, 'a') as f:
            f.write(json.dumps(log_entry) + "\n")
            
        # Update command count if this is a command activity
        if activity_type == "command":
            self.update_system_state({
                "command_count": self.system_state["command_count"] + 1,
                "last_command": {
                    "timestamp": log_entry["timestamp"],
                    "user_id": user_id,
                    "command": details.get("command", "")
                }
            })
            
        return log_entry
    
    def get_recent_activities(self, activity_type: str = None, hours: int = 24) -> List[Dict[str, Any]]:
        """Get recent activities from the logs
        
        Args:
            activity_type: Filter by activity type (optional)
            hours: Number of hours to look back
            
        Returns:
            List of activity log entries
        """
        # Calculate the cutoff time
        cutoff_time = datetime.now() - timedelta(hours=hours)
        cutoff_str = cutoff_time.isoformat()
        
        activities = []
        
        # Get log files from the past few days
        days_to_check = max(1, hours // 24 + 2)  # Add buffer for timezone differences
        for i in range(days_to_check):
            date = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
            log_file = self.logs_dir / f"activity_{date}.jsonl"
            
            if not log_file.exists():
                continue
                
            # Read log entries
            with open(log_file, 'r') as f:
                for line in f:
                    try:
                        entry = json.loads(line.strip())
                        
                        # Check timestamp
                        if entry.get("timestamp", "") < cutoff_str:
                            continue
                            
                        # Check activity type
                        if activity_type and entry.get("type") != activity_type:
                            continue
                            
                        activities.append(entry)
                    except (json.JSONDecodeError, KeyError):
                        logger.warning(f"Malformed log entry: {line}")
        
        # Sort by timestamp (newest first)
        activities.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
        
        return activities
    
    def save_insight(self, insight_type: str, content: Dict[str, Any]) -> str:
        """Save an AI-generated insight
        
        Args:
            insight_type: Type of insight (e.g., "system_health", "user_behavior")
            content: Insight content
            
        Returns:
            File path where insight was saved
        """
        # Skip if insights are disabled
        if not self.system_state.get("insights_enabled", True):
            return ""
            
        # Create insights directory for this type if it doesn't exist
        type_dir = self.insights_dir / insight_type
        os.makedirs(type_dir, exist_ok=True)
        
        # Generate a timestamp-based filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        insight_file = type_dir / f"{timestamp}_{insight_type}.json"
        
        # Add metadata
        insight_data = {
            "timestamp": datetime.now().isoformat(),
            "type": insight_type,
            "content": content
        }
        
        # Save insight
        with open(insight_file, 'w') as f:
            json.dump(insight_data, f, indent=2)
            
        logger.info(f"Saved {insight_type} insight to {insight_file}")
        
        return str(insight_file)
    
    def get_latest_insights(self, insight_type: str = None, limit: int = 5) -> List[Dict[str, Any]]:
        """Get latest insights
        
        Args:
            insight_type: Filter by insight type (optional)
            limit: Maximum number of insights to return
            
        Returns:
            List of insights
        """
        insights = []
        
        # If type is specified, only look in that directory
        if insight_type:
            type_dir = self.insights_dir / insight_type
            if not type_dir.exists():
                return []
                
            for file_path in sorted(type_dir.glob("*.json"), reverse=True):
                try:
                    with open(file_path, 'r') as f:
                        insight = json.load(f)
                        insights.append(insight)
                        
                        if len(insights) >= limit:
                            break
                except (json.JSONDecodeError, FileNotFoundError):
                    logger.warning(f"Error reading insight file: {file_path}")
        else:
            # Look for insights of all types
            all_files = []
            for type_dir in self.insights_dir.glob("*/"):
                all_files.extend(type_dir.glob("*.json"))
                
            # Sort by modification time (newest first)
            all_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
            
            # Load the latest insights
            for file_path in all_files[:limit]:
                try:
                    with open(file_path, 'r') as f:
                        insight = json.load(f)
                        insights.append(insight)
                except (json.JSONDecodeError, FileNotFoundError):
                    logger.warning(f"Error reading insight file: {file_path}")
        
        return insights
    
    def create_system_snapshot(self, snapshot_data: Dict[str, Any]) -> str:
        """Create a snapshot of the system state
        
        Args:
            snapshot_data: Additional snapshot data
            
        Returns:
            File path where snapshot was saved
        """
        # Generate a timestamp-based filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        snapshot_file = self.snapshots_dir / f"snapshot_{timestamp}.json"
        
        # Combine current system state with snapshot data
        snapshot = {
            "timestamp": datetime.now().isoformat(),
            "system_state": self.system_state,
            "data": snapshot_data
        }
        
        # Save snapshot
        with open(snapshot_file, 'w') as f:
            json.dump(snapshot, f, indent=2)
            
        logger.info(f"Created system snapshot: {snapshot_file}")
        
        return str(snapshot_file)
    
    def get_latest_snapshot(self) -> Optional[Dict[str, Any]]:
        """Get the latest system snapshot
        
        Returns:
            Latest snapshot or None if no snapshots exist
        """
        # Get all snapshot files
        snapshot_files = list(self.snapshots_dir.glob("snapshot_*.json"))
        
        if not snapshot_files:
            return None
            
        # Sort by modification time (newest first)
        snapshot_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
        
        # Load the latest snapshot
        try:
            with open(snapshot_files[0], 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            logger.error(f"Error reading snapshot file: {snapshot_files[0]}")
            return None

# Create a global memory instance
_memory = Memory()

def update_system_state(updates: Dict[str, Any]) -> Dict[str, Any]:
    """Update system state using the global memory instance"""
    return _memory.update_system_state(updates)

def get_system_state() -> Dict[str, Any]:
    """Get system state using the global memory instance"""
    return _memory.get_system_state()

def log_activity(activity_type: str, details: Dict[str, Any], user_id: str = None) -> Dict[str, Any]:
    """Log an activity using the global memory instance"""
    return _memory.log_activity(activity_type, details, user_id)

def get_recent_activities(activity_type: str = None, hours: int = 24) -> List[Dict[str, Any]]:
    """Get recent activities using the global memory instance"""
    return _memory.get_recent_activities(activity_type, hours)

def save_insight(insight_type: str, content: Dict[str, Any]) -> str:
    """Save an insight using the global memory instance"""
    return _memory.save_insight(insight_type, content)

def get_latest_insights(insight_type: str = None, limit: int = 5) -> List[Dict[str, Any]]:
    """Get latest insights using the global memory instance"""
    return _memory.get_latest_insights(insight_type, limit)

def create_system_snapshot(snapshot_data: Dict[str, Any]) -> str:
    """Create a system snapshot using the global memory instance"""
    return _memory.create_system_snapshot(snapshot_data)

def get_latest_snapshot() -> Optional[Dict[str, Any]]:
    """Get the latest system snapshot using the global memory instance"""
    return _memory.get_latest_snapshot() 