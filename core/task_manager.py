"""
NovaOps Task Manager - Core task and card system with Supabase/Notion sync
Manages all tasks across the MystiConnect ecosystem
"""

import os
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Union
from dataclasses import dataclass, asdict
from enum import Enum
import asyncio
import aiofiles
import uuid
from pathlib import Path
from contextlib import asynccontextmanager

# Add project root to path for imports
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from integrations.supabase_connector import SupabaseConnector
from integrations.notion_connector import NotionConnector

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('novaops.task_manager')

class TaskError(Exception):
    """Base exception class for task manager errors"""
    pass

# Task status enum
class TaskStatus(Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    BLOCKED = "blocked"
    CANCELLED = "cancelled"
    OVERDUE = "overdue"

# Task priority enum
class TaskPriority(Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    BACKLOG = "backlog"

@dataclass
class Task:
    """Task data model"""
    id: str
    title: str
    description: str
    status: TaskStatus
    priority: TaskPriority
    created_at: datetime
    updated_at: datetime
    due_date: Optional[datetime] = None
    assigned_to: Optional[str] = None
    tags: List[str] = None
    project_id: Optional[str] = None
    parent_task_id: Optional[str] = None
    subtasks: List[str] = None
    attachments: List[Dict[str, str]] = None
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.tags is None:
            self.tags = []
        if self.subtasks is None:
            self.subtasks = []
        if self.attachments is None:
            self.attachments = []
        if self.metadata is None:
            self.metadata = {}
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert task to dictionary"""
        data = asdict(self)
        data['status'] = self.status.value
        data['priority'] = self.priority.value
        data['created_at'] = self.created_at.isoformat()
        data['updated_at'] = self.updated_at.isoformat()
        if self.due_date:
            data['due_date'] = self.due_date.isoformat()
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Task':
        """Create task from dictionary"""
        data['status'] = TaskStatus(data['status'])
        data['priority'] = TaskPriority(data['priority'])
        data['created_at'] = datetime.fromisoformat(data['created_at'])
        data['updated_at'] = datetime.fromisoformat(data['updated_at'])
        if data.get('due_date'):
            data['due_date'] = datetime.fromisoformat(data['due_date'])
        return cls(**data)

class TaskManager:
    """Main task management system"""
    
    def __init__(self):
        # Async-safe state
        self._tasks_lock = asyncio.Lock()
        self._sync_lock = asyncio.Lock()
        self._file_lock = asyncio.Lock()
        
        # Core state
        self.tasks: Dict[str, Task] = {}
        self.task_file = Path("data/tasks/tasks.json")
        self.supabase_client = None
        self.notion_client = None
        
        # Initialize
        self._init_storage()
        self._init_sync_clients()
        asyncio.create_task(self._load_tasks())
        logger.info("TaskManager initialized")
    
    def _init_storage(self):
        """Initialize local storage"""
        self.task_file.parent.mkdir(parents=True, exist_ok=True)
        if not self.task_file.exists():
            self.task_file.write_text('{}')
    
    def _init_sync_clients(self):
        """Initialize Supabase and Notion clients"""
        try:
            # Supabase initialization
            supabase_url = os.getenv('SUPABASE_URL')
            supabase_key = os.getenv('SUPABASE_ANON_KEY')
            
            if supabase_url and supabase_key:
                from supabase import create_client
                self.supabase_client = create_client(supabase_url, supabase_key)
                logger.info("Supabase client initialized")
            else:
                logger.warning("Supabase credentials not found - running in local mode")
        except ImportError:
            logger.warning("Supabase package not installed - running in local mode")
        except Exception as e:
            logger.error(f"Failed to initialize Supabase: {e}")
        
        try:
            # Notion initialization
            notion_token = os.getenv('NOTION_TOKEN')
            
            if notion_token:
                from notion_client import Client
                self.notion_client = Client(auth=notion_token)
                logger.info("Notion client initialized")
            else:
                logger.warning("Notion token not found - running in local mode")
        except ImportError:
            logger.warning("Notion package not installed - running in local mode")
        except Exception as e:
            logger.error(f"Failed to initialize Notion: {e}")
    
    async def _load_tasks(self):
        """Load tasks from storage"""
        try:
            async with self._file_lock:
                async with aiofiles.open(self.task_file, 'r', encoding='utf-8') as f:
                    content = await f.read()
                    data = json.loads(content)
                    
            async with self._tasks_lock:
                for task_id, task_data in data.items():
                    self.tasks[task_id] = Task.from_dict(task_data)
            
            logger.info(f"Loaded {len(self.tasks)} tasks")
        except Exception as e:
            logger.error(f"Failed to load tasks: {e}")
    
    async def _save_tasks(self):
        """Save tasks to storage"""
        try:
            async with self._tasks_lock:
                data = {task_id: task.to_dict() for task_id, task in self.tasks.items()}
            
            async with self._file_lock:
                async with aiofiles.open(self.task_file, 'w', encoding='utf-8') as f:
                    await f.write(json.dumps(data, indent=2))
            
            logger.debug("Tasks saved to local storage")
        except Exception as e:
            logger.error(f"Failed to save tasks: {e}")
    
    async def _sync_to_supabase(self, task: Task):
        """Sync task to Supabase"""
        async with self._sync_lock:
            if not self.supabase_client:
                return
            
            try:
                task_data = task.to_dict()
                # Check if task exists
                response = await self.supabase_client.table('tasks').select('id').eq('id', task.id).execute()
                
                if response.data:
                    # Update existing task
                    await self.supabase_client.table('tasks').update(task_data).eq('id', task.id).execute()
                else:
                    # Insert new task
                    await self.supabase_client.table('tasks').insert(task_data).execute()
                
                logger.debug(f"Task {task.id} synced to Supabase")
            except Exception as e:
                logger.error(f"Failed to sync task to Supabase: {e}")
    
    async def _sync_to_notion(self, task: Task):
        """Sync task to Notion"""
        async with self._sync_lock:
            if not self.notion_client:
                return
            
            try:
                from integrations.notion_connector import NotionConnector
                
                # Get Notion database ID from environment or config
                notion_db_id = os.getenv('NOTION_DATABASE_ID')
                
                if not notion_db_id:
                    logger.warning("No Notion database ID found - skipping sync")
                    return
                
                # Initialize connector with our client and database ID
                connector = NotionConnector()
                
                # Convert task to dictionary for the connector
                task_dict = task.to_dict()
                
                # Check if the task has a Notion ID in metadata
                notion_id = task.metadata.get('notion_id')
                
                if notion_id:
                    # Update existing task in Notion
                    success = await connector.update_task(notion_id, task_dict)
                    if success:
                        logger.debug(f"Task {task.id} updated in Notion (ID: {notion_id})")
                    else:
                        logger.error(f"Failed to update task {task.id} in Notion")
                else:
                    # Create new task in Notion
                    notion_id = await connector.create_task(task_dict)
                    if notion_id:
                        # Store Notion ID in task metadata
                        task.metadata['notion_id'] = notion_id
                        await self._save_tasks()
                        logger.debug(f"Task {task.id} created in Notion (ID: {notion_id})")
                    else:
                        logger.error(f"Failed to create task {task.id} in Notion")
            except ImportError:
                logger.warning("Notion connector not available - skipping sync")
            except Exception as e:
                logger.error(f"Failed to sync task to Notion: {e}")
    
    @asynccontextmanager
    async def _task_transaction(self, task_id: Optional[str] = None):
        """Context manager for async-safe task operations
        
        Args:
            task_id: Optional specific task ID to lock
        """
        async with self._tasks_lock:
            try:
                yield
            finally:
                await self._save_tasks()  # Auto-save on transaction completion
    
    async def create_task(self, title: str, description: str, 
                   priority: Union[str, TaskPriority] = TaskPriority.MEDIUM,
                   assigned_to: Optional[str] = None,
                   due_date: Optional[datetime] = None,
                   tags: Optional[List[str]] = None,
                   project_id: Optional[str] = None,
                   parent_task_id: Optional[str] = None,
                   metadata: Optional[Dict[str, Any]] = None) -> Task:
        """Create a new task"""
        # Generate unique ID
        task_id = f"task_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(self.tasks)}"
        
        # Convert priority if string
        if isinstance(priority, str):
            priority = TaskPriority(priority)
        
        # Create task
        task = Task(
            id=task_id,
            title=title,
            description=description,
            status=TaskStatus.PENDING,
            priority=priority,
            created_at=datetime.now(),
            updated_at=datetime.now(),
            due_date=due_date,
            assigned_to=assigned_to,
            tags=tags or [],
            project_id=project_id,
            parent_task_id=parent_task_id,
            metadata=metadata or {}
        )
        
        async with self._task_transaction():
            # Store task
            self.tasks[task_id] = task
            
            # Sync to external services
            await asyncio.gather(
                self._sync_to_supabase(task),
                self._sync_to_notion(task)
            )
        
        logger.info(f"Created task: {task_id} - {title}")
        return task
    
    async def get_task(self, task_id: str) -> Optional[Task]:
        """Get a task by ID"""
        async with self._tasks_lock:
            return self.tasks.get(task_id)
    
    async def update_task(self, task_id: str, **kwargs) -> Optional[Task]:
        """Update a task"""
        async with self._task_transaction(task_id):
            task = self.tasks.get(task_id)
            if not task:
                logger.error(f"Task not found: {task_id}")
                return None
            
            # Update fields
            for key, value in kwargs.items():
                if hasattr(task, key):
                    if key == 'status' and isinstance(value, str):
                        value = TaskStatus(value)
                    elif key == 'priority' and isinstance(value, str):
                        value = TaskPriority(value)
                    setattr(task, key, value)
            
            # Update timestamp
            task.updated_at = datetime.now()
            
            # Check if task is overdue
            if task.due_date and task.due_date < datetime.now() and task.status != TaskStatus.COMPLETED:
                task.status = TaskStatus.OVERDUE
            
            # Sync to external services
            await asyncio.gather(
                self._sync_to_supabase(task),
                self._sync_to_notion(task)
            )
        
        logger.info(f"Updated task: {task_id}")
        return task
    
    async def delete_task(self, task_id: str) -> bool:
        """Delete a task"""
        async with self._task_transaction(task_id):
            if task_id not in self.tasks:
                logger.error(f"Task not found: {task_id}")
                return False
            
            # Remove task
            del self.tasks[task_id]
            
            # Delete from external services
            if self.supabase_client:
                try:
                    await self.supabase_client.table('tasks').delete().eq('id', task_id).execute()
                except Exception as e:
                    logger.error(f"Failed to delete from Supabase: {e}")
            
            logger.info(f"Deleted task: {task_id}")
            return True
    
    async def find_tasks(self, status: Optional[TaskStatus] = None,
                  priority: Optional[TaskPriority] = None,
                  assigned_to: Optional[str] = None,
                  tags: Optional[List[str]] = None,
                  project_id: Optional[str] = None,
                  limit: Optional[int] = None) -> List[Task]:
        """Find tasks matching criteria"""
        async with self._tasks_lock:
            results = []
            
            for task in self.tasks.values():
                # Check filters
                if status and task.status != status:
                    continue
                if priority and task.priority != priority:
                    continue
                if assigned_to and task.assigned_to != assigned_to:
                    continue
                if project_id and task.project_id != project_id:
                    continue
                if tags and not any(tag in task.tags for tag in tags):
                    continue
                
                results.append(task)
            
            # Sort by priority and due date
            results.sort(key=lambda t: (
                t.priority.value if t.priority else 999,
                t.due_date or datetime.max
            ))
            
            # Apply limit
            if limit:
                results = results[:limit]
            
            return results
    
    async def get_pending_tasks(self, assigned_to: Optional[str] = None) -> List[Task]:
        """Get all pending tasks"""
        return await self.find_tasks(status=TaskStatus.PENDING, assigned_to=assigned_to)
    
    async def get_overdue_tasks(self, assigned_to: Optional[str] = None) -> List[Task]:
        """Get all overdue tasks"""
        async with self._tasks_lock:
            overdue = []
            for task in self.tasks.values():
                if task.due_date and task.due_date < datetime.now() and task.status != TaskStatus.COMPLETED:
                    if not assigned_to or task.assigned_to == assigned_to:
                        overdue.append(task)
            return overdue
    
    async def get_due_soon_tasks(self, days: int = 3, assigned_to: Optional[str] = None) -> List[Task]:
        """Get tasks due within specified days"""
        async with self._tasks_lock:
            due_soon = []
            threshold = datetime.now() + timedelta(days=days)
            
            for task in self.tasks.values():
                if task.due_date and task.due_date <= threshold and task.status != TaskStatus.COMPLETED:
                    if not assigned_to or task.assigned_to == assigned_to:
                        due_soon.append(task)
            
            return due_soon
    
    async def complete_task(self, task_id: str) -> Optional[Task]:
        """Mark a task as completed"""
        return await self.update_task(task_id, status=TaskStatus.COMPLETED)
    
    async def assign_task(self, task_id: str, assignee: str) -> Optional[Task]:
        """Assign a task to someone"""
        return await self.update_task(task_id, assigned_to=assignee)
    
    async def add_subtask(self, parent_id: str, subtask_title: str, 
                   subtask_description: str) -> Optional[Task]:
        """Add a subtask to a parent task"""
        parent = await self.get_task(parent_id)
        if not parent:
            logger.error(f"Parent task not found: {parent_id}")
            return None
        
        # Create subtask
        subtask = await self.create_task(
            title=subtask_title,
            description=subtask_description,
            priority=parent.priority,
            assigned_to=parent.assigned_to,
            parent_task_id=parent_id,
            project_id=parent.project_id,
            tags=parent.tags
        )
        
        # Update parent's subtasks list
        parent.subtasks.append(subtask.id)
        await self._save_tasks()
        
        return subtask
    
    async def get_task_stats(self) -> Dict[str, Any]:
        """Get task statistics"""
        async with self._tasks_lock:
            stats = {
                'total': len(self.tasks),
                'by_status': {},
                'by_priority': {},
                'overdue': len(await self.get_overdue_tasks()),
                'due_soon': len(await self.get_due_soon_tasks()),
                'completion_rate': 0
            }
            
            # Count by status
            for status in TaskStatus:
                count = len([t for t in self.tasks.values() if t.status == status])
                stats['by_status'][status.value] = count
            
            # Count by priority
            for priority in TaskPriority:
                count = len([t for t in self.tasks.values() if t.priority == priority])
                stats['by_priority'][priority.value] = count
            
            # Calculate completion rate
            if stats['total'] > 0:
                completed = stats['by_status'].get(TaskStatus.COMPLETED.value, 0)
                stats['completion_rate'] = (completed / stats['total']) * 100
            
            return stats
    
    async def export_tasks(self, format: str = 'json') -> Union[str, Dict[str, Any]]:
        """Export tasks in specified format"""
        async with self._tasks_lock:
            if format == 'json':
                return json.dumps({
                    'tasks': [task.to_dict() for task in self.tasks.values()],
                    'metadata': {
                        'exported_at': datetime.now().isoformat(),
                        'total_tasks': len(self.tasks)
                    }
                }, indent=2)
            else:
                raise ValueError(f"Unsupported export format: {format}")
    
    async def sync_all_tasks(self):
        """Sync all tasks to external services"""
        async with self._tasks_lock:
            tasks = list(self.tasks.values())
        
        # Sync each task
        for task in tasks:
            await asyncio.gather(
                self._sync_to_supabase(task),
                self._sync_to_notion(task)
            )
        
        logger.info(f"Synced {len(tasks)} tasks to external services")

# Singleton instance
_task_manager_instance = None

async def get_task_manager() -> TaskManager:
    """Get or create TaskManager instance"""
    global _task_manager_instance
    if _task_manager_instance is None:
        _task_manager_instance = TaskManager()
        await _task_manager_instance._load_tasks()
    return _task_manager_instance

async def main():
    """Main entry point"""
    try:
        task_manager = await get_task_manager()
        
        # Example: Create a task
        task = await task_manager.create_task(
            title="Test Task",
            description="This is a test task",
            priority=TaskPriority.HIGH,
            due_date=datetime.now() + timedelta(days=1)
        )
        
        # Example: Update task
        updated_task = await task_manager.update_task(
            task.id,
            status=TaskStatus.IN_PROGRESS
        )
        
        # Example: Get stats
        stats = await task_manager.get_task_stats()
        print("Task Stats:", stats)
        
    except Exception as e:
        logger.error(f"Error in main: {e}")

if __name__ == "__main__":
    asyncio.run(main())