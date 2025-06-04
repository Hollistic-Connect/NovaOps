"""
NovaOps Permissions Manager

This module manages permissions, access control, and vesting schedules for founders.
It loads ownership and access rules from the knowledge base and enforces them.
"""

import os
import json
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, Any, List, Optional, Union, Tuple

# Configure logging
logger = logging.getLogger('novaops.core.permissions')

# Import Knowledge Manager
from core.knowledge_manager import KnowledgeManager

# Founder IDs
FOUNDERS = {
    "dylan": {
        "name": "Dylan Seybold",
        "role": "CEO",
        "trust": "Seybold Sovereign Trust"
    },
    "landon": {
        "name": "Landon",
        "role": "CTO",
        "trust": "Landon Growth Trust"
    },
    "bruce": {
        "name": "Bruce",
        "role": "COO",
        "trust": "Bruce Legacy Trust"
    }
}

# Default access levels if no knowledge doc is found
DEFAULT_ACCESS_LEVELS = {
    "dylan": 5,  # Super admin
    "landon": 3,  # Standard admin
    "bruce": 3    # Standard admin
}

# Default vesting schedule if no knowledge doc is found
DEFAULT_VESTING = {
    "dylan": {
        "initial_equity": 65,
        "vested": 100  # 100% vested
    },
    "landon": {
        "initial_equity": 20,
        "vested": 33,   # 33% vested initially
        "vesting_start": "2025-07-01",  # July 1, 2025 - Marijuana lounge opening
        "vesting_period": 365  # 1 year vesting period
    },
    "bruce": {
        "initial_equity": 15,
        "vested": 33,   # 33% vested initially
        "vesting_start": "2025-08-15",  # After school completion
        "vesting_period": 730  # 2 year vesting period
    }
}

class PermissionsManager:
    """Manages access permissions and vesting schedules"""
    
    def __init__(self, knowledge_manager=None):
        """Initialize the permissions manager
        
        Args:
            knowledge_manager: Knowledge manager instance
        """
        self.knowledge = knowledge_manager or KnowledgeManager()
        
        # Initialize memory directory
        self.memory_dir = Path(__file__).parent.parent / "memory"
        os.makedirs(self.memory_dir, exist_ok=True)
        
        # Vesting history file
        self.vesting_history_file = self.memory_dir / "vesting_history.json"
        
        # Load permissions data from knowledge base
        self._load_permissions_data()
        
        # Load vesting history
        self.vesting_history = self._load_vesting_history()
        
        logger.info("Permissions Manager initialized")
        
    def _load_permissions_data(self):
        """Load permissions data from knowledge base"""
        # Load ownership matrix
        ownership_matrix = self.knowledge.get_document("06_legal_and_compliance/ownership_matrix")
        if ownership_matrix:
            logger.info("Loaded ownership matrix from knowledge base")
            # In a real implementation, we would parse the document
            # For now, use default values
        else:
            logger.warning("Ownership matrix not found in knowledge base, using defaults")
            
        # Load founder roles and compensation
        founder_roles = self.knowledge.get_document("06_legal_and_compliance/founder_roles")
        if founder_roles:
            logger.info("Loaded founder roles from knowledge base")
            # In a real implementation, we would parse the document
        else:
            logger.warning("Founder roles not found in knowledge base, using defaults")
            
        # Load superuser map
        superuser_map = self.knowledge.get_document("00_manifest/superuser_map")
        if superuser_map:
            logger.info("Loaded superuser map from knowledge base")
            # In a real implementation, we would parse the document
        else:
            logger.warning("Superuser map not found in knowledge base, using defaults")
            
        # For now, use default values
        self.access_levels = DEFAULT_ACCESS_LEVELS
        self.vesting_schedules = DEFAULT_VESTING
    
    def _load_vesting_history(self) -> Dict[str, List[Dict[str, Any]]]:
        """Load vesting history from file"""
        if not self.vesting_history_file.exists():
            # Create initial vesting history
            initial_history = {founder_id: [] for founder_id in FOUNDERS.keys()}
            
            # Add initial vesting entries
            for founder_id, schedule in self.vesting_schedules.items():
                initial_history[founder_id].append({
                    "date": datetime.now().isoformat(),
                    "vested_percentage": schedule.get("vested", 0),
                    "reason": "Initial vesting"
                })
                
            # Save initial history
            with open(self.vesting_history_file, 'w') as f:
                json.dump(initial_history, f, indent=2)
                
            return initial_history
        
        # Load existing history
        try:
            with open(self.vesting_history_file, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            logger.error("Vesting history file corrupted, creating new one")
            return {founder_id: [] for founder_id in FOUNDERS.keys()}
    
    def check_permission(self, user_id: str, action: str, resource: str = None) -> Tuple[bool, str]:
        """Check if a user has permission to perform an action
        
        Args:
            user_id: User ID (founder ID)
            action: Action to perform (e.g., "edit", "view", "approve")
            resource: Resource to act on (e.g., "task", "budget", "strategy")
            
        Returns:
            Tuple of (allowed, reason)
        """
        # Check if user exists
        if user_id not in self.access_levels:
            return False, f"Unknown user: {user_id}"
        
        # Super admin check
        if self.access_levels[user_id] >= 5:
            return True, "Super admin override"
        
        # For now, use a simple role-based approach
        # In a real implementation, we would check specific permissions
        # based on the ownership matrix and other rules
        
        # Critical operations require level 5
        if action in ["shutdown", "override_security", "modify_ownership"]:
            return False, f"Action {action} requires super admin access"
        
        # Financial operations require level 4
        if action in ["approve_payment", "modify_budget", "financial_report"]:
            if self.access_levels[user_id] >= 4:
                return True, "Financial admin access"
            return False, f"Action {action} requires financial admin access"
        
        # Standard admin operations require level 3
        if action in ["assign_task", "edit_content", "publish"]:
            if self.access_levels[user_id] >= 3:
                return True, "Admin access"
            return False, f"Action {action} requires admin access"
        
        # By default, allow actions for level 1+
        if self.access_levels[user_id] >= 1:
            return True, "Standard access"
            
        return False, "Insufficient permissions"
    
    def get_vesting_status(self, founder_id: str) -> Dict[str, Any]:
        """Get current vesting status for a founder
        
        Args:
            founder_id: Founder ID
            
        Returns:
            Vesting status information
        """
        if founder_id not in self.vesting_schedules:
            return {"error": f"Unknown founder: {founder_id}"}
        
        schedule = self.vesting_schedules[founder_id]
        history = self.vesting_history.get(founder_id, [])
        
        # If fully vested from the beginning
        if "vesting_period" not in schedule:
            return {
                "founder": founder_id,
                "initial_equity": schedule["initial_equity"],
                "current_vested_percentage": 100,
                "fully_vested": True,
                "vesting_history": history
            }
        
        # Calculate time-based vesting
        vesting_start = datetime.fromisoformat(schedule["vesting_start"]) 
        vesting_period = schedule["vesting_period"]  # in days
        vesting_end = vesting_start + timedelta(days=vesting_period)
        
        today = datetime.now()
        
        # If vesting hasn't started yet
        if today < vesting_start:
            return {
                "founder": founder_id,
                "initial_equity": schedule["initial_equity"],
                "current_vested_percentage": schedule["vested"],
                "fully_vested": False,
                "vesting_start": schedule["vesting_start"],
                "vesting_end": vesting_end.isoformat(),
                "days_until_vesting_starts": (vesting_start - today).days,
                "vesting_history": history
            }
        
        # If vesting period is over
        if today >= vesting_end:
            return {
                "founder": founder_id,
                "initial_equity": schedule["initial_equity"],
                "current_vested_percentage": 100,
                "fully_vested": True,
                "vesting_complete_date": vesting_end.isoformat(),
                "vesting_history": history
            }
        
        # In the middle of vesting period
        days_since_start = (today - vesting_start).days
        vesting_progress = days_since_start / vesting_period
        
        # Linear vesting from initial percentage to 100%
        initial_vested = schedule["vested"]
        remaining_to_vest = 100 - initial_vested
        current_vested = initial_vested + (remaining_to_vest * vesting_progress)
        
        return {
            "founder": founder_id,
            "initial_equity": schedule["initial_equity"],
            "current_vested_percentage": current_vested,
            "vesting_progress_percentage": vesting_progress * 100,
            "fully_vested": False,
            "vesting_start": schedule["vesting_start"],
            "vesting_end": vesting_end.isoformat(),
            "days_elapsed": days_since_start,
            "days_remaining": (vesting_end - today).days,
            "vesting_history": history
        }
    
    def record_vesting_event(self, founder_id: str, percentage: float, reason: str) -> bool:
        """Record a vesting event for a founder
        
        Args:
            founder_id: Founder ID
            percentage: New vested percentage
            reason: Reason for vesting event
            
        Returns:
            Success flag
        """
        if founder_id not in self.vesting_history:
            logger.error(f"Cannot record vesting event for unknown founder: {founder_id}")
            return False
        
        # Add vesting event
        self.vesting_history[founder_id].append({
            "date": datetime.now().isoformat(),
            "vested_percentage": percentage,
            "reason": reason
        })
        
        # Save updated history
        with open(self.vesting_history_file, 'w') as f:
            json.dump(self.vesting_history, f, indent=2)
            
        logger.info(f"Recorded vesting event for {founder_id}: {percentage}% vested - {reason}")
        return True
    
    def get_equity_allocation(self) -> Dict[str, Any]:
        """Get current equity allocation for all founders
        
        Returns:
            Equity allocation information
        """
        allocation = {}
        
        for founder_id in self.vesting_schedules.keys():
            vesting_status = self.get_vesting_status(founder_id)
            initial_equity = self.vesting_schedules[founder_id]["initial_equity"]
            
            # Calculate effective equity based on vesting
            vested_percentage = vesting_status.get("current_vested_percentage", 0)
            effective_equity = initial_equity * (vested_percentage / 100)
            
            allocation[founder_id] = {
                "name": FOUNDERS.get(founder_id, {}).get("name", founder_id),
                "initial_equity": initial_equity,
                "vested_percentage": vested_percentage,
                "effective_equity": effective_equity
            }
        
        return allocation

# Create a global permissions manager instance
_permissions_manager = PermissionsManager()

def check_permission(user_id: str, action: str, resource: str = None) -> Tuple[bool, str]:
    """Check if a user has permission using the global permissions manager"""
    return _permissions_manager.check_permission(user_id, action, resource)

def get_vesting_status(founder_id: str) -> Dict[str, Any]:
    """Get vesting status using the global permissions manager"""
    return _permissions_manager.get_vesting_status(founder_id)

def record_vesting_event(founder_id: str, percentage: float, reason: str) -> bool:
    """Record a vesting event using the global permissions manager"""
    return _permissions_manager.record_vesting_event(founder_id, percentage, reason)

def get_equity_allocation() -> Dict[str, Any]:
    """Get equity allocation using the global permissions manager"""
    return _permissions_manager.get_equity_allocation() 