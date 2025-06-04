"""
NovaOps Logger

This module provides a timestamped logging system for NovaOps:
- Records all actions and events
- Formats logs with timestamps
- Saves logs to disk
"""

import os
import json
import logging
from datetime import datetime
from typing import Dict, Any, List, Optional
from pathlib import Path

# Root directory for logs
ROOT_DIR = Path(__file__).parent.parent.parent
LOG_DIR = ROOT_DIR / 'logs'

# Ensure log directory exists
os.makedirs(LOG_DIR, exist_ok=True)

# Configure standard Python logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(LOG_DIR / 'novaops.log')
    ]
)

# Get logger
logger = logging.getLogger('novaops.memory.logger')

class ActionLogger:
    """Logger for NovaOps actions and events"""
    
    def __init__(self):
        """Initialize the action logger"""
        self.actions = []
        self.log_file = LOG_DIR / 'actions.log'
    
    def log_action(self, agent: str, action: str, 
                  status: str = "success", details: Dict[str, Any] = None):
        """Log an action
        
        Args:
            agent: Name of the agent performing the action
            action: Name of the action performed
            status: Status of the action (success, error, etc.)
            details: Additional details about the action
        """
        timestamp = datetime.now().isoformat()
        
        log_entry = {
            "timestamp": timestamp,
            "agent": agent,
            "action": action,
            "status": status,
            "details": details or {}
        }
        
        # Add to in-memory log
        self.actions.append(log_entry)
        
        # Write to log file
        try:
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(log_entry) + '\n')
        except Exception as e:
            logger.error(f"Failed to write to action log: {str(e)}")
        
        # Log to standard Python logger as well
        log_message = f"{agent} - {action} - {status}"
        if details:
            log_message += f" - {json.dumps(details)}"
        logger.info(log_message)
    
    def get_recent_actions(self, count: int = 10) -> List[Dict[str, Any]]:
        """Get recent actions
        
        Args:
            count: Number of recent actions to return
            
        Returns:
            List of recent actions
        """
        return self.actions[-count:] if self.actions else []
    
    def get_agent_actions(self, agent: str, count: int = 10) -> List[Dict[str, Any]]:
        """Get recent actions by a specific agent
        
        Args:
            agent: Name of the agent
            count: Maximum number of actions to return
            
        Returns:
            List of recent actions by the agent
        """
        agent_actions = [a for a in self.actions if a["agent"] == agent]
        return agent_actions[-count:] if agent_actions else []

# Create global logger instance
action_logger = ActionLogger()

def log_action(agent: str, action: str, status: str = "success", details: Dict[str, Any] = None):
    """Log an action using the global logger
    
    Args:
        agent: Name of the agent performing the action
        action: Name of the action performed
        status: Status of the action (success, error, etc.)
        details: Additional details about the action
    """
    action_logger.log_action(agent, action, status, details)

def get_recent_actions(count: int = 10) -> List[Dict[str, Any]]:
    """Get recent actions using the global logger
    
    Args:
        count: Number of recent actions to return
        
    Returns:
        List of recent actions
    """
    return action_logger.get_recent_actions(count)

def get_agent_actions(agent: str, count: int = 10) -> List[Dict[str, Any]]:
    """Get recent actions by a specific agent using the global logger
    
    Args:
        agent: Name of the agent
        count: Maximum number of actions to return
        
    Returns:
        List of recent actions by the agent
    """
    return action_logger.get_agent_actions(agent, count)

def get_activity_log(count: int = 50) -> List[Dict[str, Any]]:
    """Get activity log for the web dashboard
    
    Args:
        count: Number of recent activities to return
        
    Returns:
        List of recent activities formatted for dashboard display
    """
    recent_actions = action_logger.get_recent_actions(count)
    
    # Format actions for dashboard display
    activities = []
    for action in recent_actions:
        activity = {
            "id": len(activities) + 1,
            "timestamp": action["timestamp"],
            "agent": action["agent"],
            "action": action["action"],
            "status": action["status"],
            "description": f"{action['agent']} - {action['action']}",
            "type": "action"
        }
        
        # Add details if available
        if action.get("details"):
            activity["details"] = action["details"]
            
        activities.append(activity)
    
    return activities 