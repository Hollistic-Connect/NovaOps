"""
NovaOps Anonymous Operation Tracker
Tracks and manages anonymous operations in the system
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime

logger = logging.getLogger("novaops.core.anonova_tracker")

class AnonOvaTracker:
    """Tracks anonymous operations and their metadata"""
    
    def __init__(self):
        self.operations: List[Dict[str, Any]] = []
        logger.info("AnonOva Tracker initialized")
    
    def track_operation(
        self,
        operation_type: str,
        metadata: Optional[Dict[str, Any]] = None,
        timestamp: Optional[datetime] = None
    ) -> str:
        """Track a new anonymous operation
        
        Args:
            operation_type: Type of operation being tracked
            metadata: Optional metadata about the operation
            timestamp: Optional custom timestamp (defaults to now)
            
        Returns:
            Operation ID
        """
        operation = {
            "id": f"anon_{len(self.operations)}_{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "type": operation_type,
            "metadata": metadata or {},
            "timestamp": timestamp or datetime.now(),
            "status": "tracked"
        }
        
        self.operations.append(operation)
        logger.debug(f"Tracked operation: {operation['id']}")
        return operation["id"]
    
    def get_operation(self, operation_id: str) -> Optional[Dict[str, Any]]:
        """Get details of a tracked operation
        
        Args:
            operation_id: ID of the operation to retrieve
            
        Returns:
            Operation details or None if not found
        """
        for op in self.operations:
            if op["id"] == operation_id:
                return op
        return None
    
    def update_operation(
        self,
        operation_id: str,
        status: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> bool:
        """Update a tracked operation
        
        Args:
            operation_id: ID of operation to update
            status: New status (if any)
            metadata: New metadata to merge (if any)
            
        Returns:
            True if operation was updated, False if not found
        """
        for op in self.operations:
            if op["id"] == operation_id:
                if status:
                    op["status"] = status
                if metadata:
                    op["metadata"].update(metadata)
                return True
        return False
    
    def get_stats(self) -> Dict[str, Any]:
        """Get tracking statistics
        
        Returns:
            Dictionary of tracking statistics
        """
        stats = {
            "total_operations": len(self.operations),
            "by_type": {},
            "by_status": {},
            "recent": self.operations[-5:] if self.operations else []
        }
        
        for op in self.operations:
            # Count by type
            op_type = op["type"]
            stats["by_type"][op_type] = stats["by_type"].get(op_type, 0) + 1
            
            # Count by status
            status = op["status"]
            stats["by_status"][status] = stats["by_status"].get(status, 0) + 1
        
        return stats

# Global tracker instance
_tracker = None

def get_tracker() -> AnonOvaTracker:
    """Get or create the global tracker instance"""
    global _tracker
    if not _tracker:
        _tracker = AnonOvaTracker()
    return _tracker

# Export key components
__all__ = ['AnonOvaTracker', 'get_tracker'] 