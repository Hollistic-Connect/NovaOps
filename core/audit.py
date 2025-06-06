"""
NovaOps Audit System
Comprehensive audit logging for all system operations
"""

import os
import json
import logging
import asyncio
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, Any, List, Optional, Union
from enum import Enum
import aiofiles
from dataclasses import dataclass, asdict

from core.database import get_database

# Configure logging
logger = logging.getLogger('novaops.audit')

class AuditLevel(Enum):
    """Audit event severity levels"""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"
    SECURITY = "security"

class AuditCategory(Enum):
    """Categories of audit events"""
    SYSTEM = "system"
    SECURITY = "security"
    DATA = "data"
    USER = "user"
    API = "api"
    TASK = "task"
    DECISION = "decision"
    FINANCIAL = "financial"
    LEGAL = "legal"
    COMMUNICATION = "communication"

@dataclass
class AuditEvent:
    """An audit event record"""
    id: str
    timestamp: datetime
    level: AuditLevel
    category: AuditCategory
    action: str
    user_id: Optional[str]
    details: Dict[str, Any]
    metadata: Dict[str, Any]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        data['level'] = self.level.value
        data['category'] = self.category.value
        return data

class AuditLogger:
    """Audit logging system"""
    
    def __init__(self):
        # Set up storage
        self.audit_dir = Path('data/audit')
        self.audit_dir.mkdir(parents=True, exist_ok=True)
        
        # Current audit file
        self.current_file = None
        self.current_date = None
        
        # Rotation settings
        self.max_file_size = int(os.getenv('AUDIT_MAX_FILE_SIZE', '100')) * 1024 * 1024  # Default 100MB
        self.retention_days = int(os.getenv('AUDIT_RETENTION_DAYS', '365'))  # Default 1 year
        
        # Event queue
        self.event_queue = asyncio.Queue()
        self.processing = False
        self._queue_lock = asyncio.Lock()
        
        # Start event processor
        self.processor_task = asyncio.create_task(self._process_events())
        
        # Database connection
        self.db = None
        asyncio.create_task(self._init_db())
    
    async def _init_db(self):
        """Initialize database connection"""
        self.db = await get_database()
        await self._create_audit_table()
    
    async def _create_audit_table(self):
        """Create audit table if it doesn't exist"""
        await self.db.execute("""
            CREATE TABLE IF NOT EXISTS audit_log (
                id TEXT PRIMARY KEY,
                timestamp TIMESTAMP NOT NULL,
                level TEXT NOT NULL,
                category TEXT NOT NULL,
                action TEXT NOT NULL,
                user_id TEXT,
                details JSONB NOT NULL,
                metadata JSONB NOT NULL
            )
        """)
    
    async def _get_current_file(self) -> Path:
        """Get current audit file with rotation"""
        today = datetime.now().date()
        
        if self.current_date != today:
            # New day, new file
            self.current_file = self.audit_dir / f"audit_{today.strftime('%Y%m%d')}.jsonl"
            self.current_date = today
        
        # Check file size
        if self.current_file.exists() and self.current_file.stat().st_size >= self.max_file_size:
            # Rotate file
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            new_file = self.audit_dir / f"audit_{self.current_date.strftime('%Y%m%d')}_{timestamp}.jsonl"
            self.current_file = new_file
        
        return self.current_file
    
    async def _process_events(self):
        """Process events from queue"""
        self.processing = True
        
        while self.processing:
            try:
                # Get next event
                event = await self.event_queue.get()
                
                # Write to file
                audit_file = await self._get_current_file()
                async with aiofiles.open(audit_file, 'a') as f:
                    await f.write(json.dumps(event.to_dict()) + '\n')
                
                # Write to database
                if self.db:
                    await self.db.execute(
                        """
                        INSERT INTO audit_log (
                            id, timestamp, level, category, action, user_id, details, metadata
                        ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
                        """,
                        event.id,
                        event.timestamp,
                        event.level.value,
                        event.category.value,
                        event.action,
                        event.user_id,
                        json.dumps(event.details),
                        json.dumps(event.metadata)
                    )
                
                # Mark task as done
                self.event_queue.task_done()
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error processing audit event: {e}")
                await asyncio.sleep(1)  # Prevent tight loop on error
    
    async def log_event(
        self,
        action: str,
        level: Union[AuditLevel, str],
        category: Union[AuditCategory, str],
        details: Dict[str, Any],
        user_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """Log an audit event"""
        # Convert string enums to enum values
        if isinstance(level, str):
            level = AuditLevel(level)
        if isinstance(category, str):
            category = AuditCategory(category)
        
        # Create event
        event = AuditEvent(
            id=f"audit_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(self.event_queue._queue)}",
            timestamp=datetime.now(),
            level=level,
            category=category,
            action=action,
            user_id=user_id,
            details=details,
            metadata=metadata or {}
        )
        
        # Add to queue
        await self.event_queue.put(event)
    
    async def cleanup_old_logs(self):
        """Clean up old audit logs"""
        try:
            cutoff_date = datetime.now() - timedelta(days=self.retention_days)
            
            # Clean up files
            for file in self.audit_dir.glob('audit_*.jsonl'):
                try:
                    # Get date from filename
                    date_str = file.stem.split('_')[1][:8]  # Extract YYYYMMDD
                    file_date = datetime.strptime(date_str, '%Y%m%d').date()
                    
                    if file_date < cutoff_date.date():
                        file.unlink()
                        logger.info(f"Deleted old audit file: {file}")
                except Exception as e:
                    logger.error(f"Error cleaning up audit file {file}: {e}")
            
            # Clean up database
            if self.db:
                await self.db.execute(
                    "DELETE FROM audit_log WHERE timestamp < $1",
                    cutoff_date
                )
            
        except Exception as e:
            logger.error(f"Error cleaning up audit logs: {e}")
    
    async def get_events(
        self,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        level: Optional[Union[AuditLevel, str]] = None,
        category: Optional[Union[AuditCategory, str]] = None,
        user_id: Optional[str] = None,
        limit: int = 100
    ) -> List[AuditEvent]:
        """Get audit events with filtering"""
        try:
            if not self.db:
                return []
            
            # Build query
            query = ["SELECT * FROM audit_log WHERE 1=1"]
            params = []
            
            if start_time:
                query.append("AND timestamp >= $" + str(len(params) + 1))
                params.append(start_time)
            
            if end_time:
                query.append("AND timestamp <= $" + str(len(params) + 1))
                params.append(end_time)
            
            if level:
                level_val = level.value if isinstance(level, AuditLevel) else level
                query.append("AND level = $" + str(len(params) + 1))
                params.append(level_val)
            
            if category:
                category_val = category.value if isinstance(category, AuditCategory) else category
                query.append("AND category = $" + str(len(params) + 1))
                params.append(category_val)
            
            if user_id:
                query.append("AND user_id = $" + str(len(params) + 1))
                params.append(user_id)
            
            # Add order and limit
            query.append("ORDER BY timestamp DESC")
            query.append("LIMIT $" + str(len(params) + 1))
            params.append(limit)
            
            # Execute query
            rows = await self.db.fetch(" ".join(query), *params)
            
            # Convert to AuditEvent objects
            events = []
            for row in rows:
                events.append(AuditEvent(
                    id=row['id'],
                    timestamp=row['timestamp'],
                    level=AuditLevel(row['level']),
                    category=AuditCategory(row['category']),
                    action=row['action'],
                    user_id=row['user_id'],
                    details=row['details'],
                    metadata=row['metadata']
                ))
            
            return events
            
        except Exception as e:
            logger.error(f"Error getting audit events: {e}")
            return []
    
    async def get_statistics(
        self,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """Get audit statistics"""
        try:
            if not self.db:
                return {}
            
            # Build query conditions
            conditions = ["1=1"]
            params = []
            
            if start_time:
                conditions.append("timestamp >= $" + str(len(params) + 1))
                params.append(start_time)
            
            if end_time:
                conditions.append("timestamp <= $" + str(len(params) + 1))
                params.append(end_time)
            
            where_clause = " AND ".join(conditions)
            
            # Get counts by level
            level_counts = await self.db.fetch(
                f"""
                SELECT level, COUNT(*) as count
                FROM audit_log
                WHERE {where_clause}
                GROUP BY level
                """,
                *params
            )
            
            # Get counts by category
            category_counts = await self.db.fetch(
                f"""
                SELECT category, COUNT(*) as count
                FROM audit_log
                WHERE {where_clause}
                GROUP BY category
                """,
                *params
            )
            
            # Get user statistics
            user_stats = await self.db.fetch(
                f"""
                SELECT 
                    user_id,
                    COUNT(*) as event_count,
                    COUNT(DISTINCT category) as category_count
                FROM audit_log
                WHERE {where_clause}
                    AND user_id IS NOT NULL
                GROUP BY user_id
                ORDER BY event_count DESC
                LIMIT 10
                """,
                *params
            )
            
            return {
                'total_events': sum(row['count'] for row in level_counts),
                'by_level': {row['level']: row['count'] for row in level_counts},
                'by_category': {row['category']: row['count'] for row in category_counts},
                'top_users': [
                    {
                        'user_id': row['user_id'],
                        'event_count': row['event_count'],
                        'category_count': row['category_count']
                    }
                    for row in user_stats
                ]
            }
            
        except Exception as e:
            logger.error(f"Error getting audit statistics: {e}")
            return {}
    
    async def close(self):
        """Close audit logger"""
        self.processing = False
        if self.processor_task:
            self.processor_task.cancel()
            try:
                await self.processor_task
            except asyncio.CancelledError:
                pass

# Global audit logger instance
_audit_logger = None

async def get_audit_logger() -> AuditLogger:
    """Get or create audit logger instance"""
    global _audit_logger
    if _audit_logger is None:
        _audit_logger = AuditLogger()
    return _audit_logger 