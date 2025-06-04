"""
NovaOps Task Master Agent

This agent manages tasks and to-dos:
- Creates, updates, and completes tasks
- Tracks assignment, priority, and due dates
- Provides task lists and summaries
- Manages recurring tasks
"""

import os
import json
import logging
import uuid
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta

# Configure logging
logger = logging.getLogger('novaops.agents.task_master')

class Agent:
    """Task Master Agent for NovaOps"""
    
    def __init__(self):
        """Initialize the Task Master agent"""
        self.name = "task_master"
        self.tasks = {}
        self.storage_path = os.path.join("memory", "tasks.json")
        
        # Load tasks from storage
        self._load_tasks()
        
        logger.info(f"Task Master agent initialized with {len(self.tasks)} tasks")
    
    def _load_tasks(self):
        """Load tasks from storage"""
        try:
            if os.path.exists(self.storage_path):
                with open(self.storage_path, 'r') as f:
                    self.tasks = json.load(f)
                logger.info(f"Loaded {len(self.tasks)} tasks from storage")
            else:
                logger.info("No task storage found, starting with empty task list")
                self.tasks = {}
        except Exception as e:
            logger.error(f"Error loading tasks: {str(e)}")
            self.tasks = {}
    
    def _save_tasks(self):
        """Save tasks to storage"""
        try:
            # Ensure directory exists
            os.makedirs(os.path.dirname(self.storage_path), exist_ok=True)
            
            with open(self.storage_path, 'w') as f:
                json.dump(self.tasks, f, indent=2)
            logger.info(f"Saved {len(self.tasks)} tasks to storage")
        except Exception as e:
            logger.error(f"Error saving tasks: {str(e)}")
    
    def process(self, command: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Process a command related to tasks
        
        Args:
            command: Command string to process
            context: Additional context
            
        Returns:
            Response data
        """
        command = command.lower().strip()
        
        # Create new task
        if any(x in command for x in ["create task", "add task", "new task"]):
            # Extract task details from command
            title = command.split("task")[-1].strip()
            assignee = context.get("user", "unassigned") if context else "unassigned"
            return self.create_task(title, assignee)
        
        # Complete task
        if any(x in command for x in ["complete task", "finish task", "mark done"]):
            # Try to extract task ID or use title matching
            task_id = None
            for tid, task in self.tasks.items():
                if tid in command:
                    task_id = tid
                    break
                elif task["title"].lower() in command.lower():
                    task_id = tid
                    break
            
            if task_id:
                return self.complete_task(task_id)
            else:
                return {"error": "Could not identify which task to complete"}
        
        # List tasks
        if any(x in command for x in ["list tasks", "show tasks", "get tasks"]):
            # Check if filtering by assignee
            assignee = None
            for word in command.split():
                if word.startswith("@"):
                    assignee = word[1:]
            
            return self.list_tasks(assignee)
        
        # Default action is to list tasks
        return self.list_tasks()
    
    def create_task(self, title: str, assignee: str = "unassigned", 
                   due_date: str = None, priority: str = "medium") -> Dict[str, Any]:
        """Create a new task
        
        Args:
            title: Task title
            assignee: Person assigned to the task
            due_date: Due date (ISO format string)
            priority: Priority level (low, medium, high)
            
        Returns:
            Created task data
        """
        # Generate task ID
        task_id = str(uuid.uuid4())[:8]
        
        # Create task object
        task = {
            "id": task_id,
            "title": title,
            "assignee": assignee,
            "status": "open",
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "due_date": due_date,
            "priority": priority,
            "completed_at": None
        }
        
        # Add to tasks
        self.tasks[task_id] = task
        
        # Save tasks
        self._save_tasks()
        
        logger.info(f"Created task {task_id}: {title}")
        
        return {
            "status": "success",
            "action": "create_task",
            "task": task
        }
    
    def complete_task(self, task_id: str) -> Dict[str, Any]:
        """Mark a task as complete
        
        Args:
            task_id: ID of the task to complete
            
        Returns:
            Updated task data
        """
        if task_id not in self.tasks:
            logger.error(f"Task not found: {task_id}")
            return {
                "status": "error",
                "action": "complete_task",
                "error": f"Task not found: {task_id}"
            }
        
        # Update task
        self.tasks[task_id]["status"] = "completed"
        self.tasks[task_id]["completed_at"] = datetime.now().isoformat()
        self.tasks[task_id]["updated_at"] = datetime.now().isoformat()
        
        # Save tasks
        self._save_tasks()
        
        logger.info(f"Completed task {task_id}: {self.tasks[task_id]['title']}")
        
        return {
            "status": "success",
            "action": "complete_task",
            "task": self.tasks[task_id]
        }
    
    def update_task(self, task_id: str, updates: Dict[str, Any]) -> Dict[str, Any]:
        """Update a task
        
        Args:
            task_id: ID of the task to update
            updates: Dictionary of fields to update
            
        Returns:
            Updated task data
        """
        if task_id not in self.tasks:
            logger.error(f"Task not found: {task_id}")
            return {
                "status": "error",
                "action": "update_task",
                "error": f"Task not found: {task_id}"
            }
        
        # Update allowed fields
        allowed_fields = ["title", "assignee", "priority", "due_date", "status"]
        for field, value in updates.items():
            if field in allowed_fields:
                self.tasks[task_id][field] = value
        
        # Always update updated_at
        self.tasks[task_id]["updated_at"] = datetime.now().isoformat()
        
        # Save tasks
        self._save_tasks()
        
        logger.info(f"Updated task {task_id}")
        
        return {
            "status": "success",
            "action": "update_task",
            "task": self.tasks[task_id]
        }
    
    def list_tasks(self, assignee: str = None, status: str = None) -> Dict[str, Any]:
        """List tasks with optional filtering
        
        Args:
            assignee: Filter by assignee
            status: Filter by status
            
        Returns:
            List of tasks matching criteria
        """
        # Filter tasks
        filtered_tasks = []
        for task_id, task in self.tasks.items():
            # Apply filters if provided
            if assignee and task["assignee"].lower() != assignee.lower():
                continue
            if status and task["status"].lower() != status.lower():
                continue
            
            # Add to filtered list
            filtered_tasks.append(task)
        
        # Sort by priority, then due date
        def sort_key(task):
            priority_order = {"high": 0, "medium": 1, "low": 2}
            priority = priority_order.get(task["priority"], 3)
            due_date = task.get("due_date", "9999-12-31")
            return (priority, due_date)
        
        filtered_tasks.sort(key=sort_key)
        
        # Build result
        result = {
            "timestamp": str(datetime.now()),
            "total_tasks": len(filtered_tasks),
            "filters": {
                "assignee": assignee,
                "status": status
            },
            "tasks": filtered_tasks
        }
        
        logger.info(f"Listed {len(filtered_tasks)} tasks")
        
        return result
    
    def get_task(self, task_id: str) -> Dict[str, Any]:
        """Get a specific task by ID
        
        Args:
            task_id: Task ID to retrieve
            
        Returns:
            Task data or error
        """
        if task_id not in self.tasks:
            logger.error(f"Task not found: {task_id}")
            return {
                "status": "error",
                "action": "get_task",
                "error": f"Task not found: {task_id}"
            }
        
        return {
            "status": "success",
            "action": "get_task",
            "task": self.tasks[task_id]
        }
    
    def get_status(self) -> Dict[str, Any]:
        """Get the current status of the agent
        
        Returns:
            Agent status data
        """
        # Count tasks by status
        open_tasks = 0
        completed_tasks = 0
        
        for task in self.tasks.values():
            if task["status"] == "open":
                open_tasks += 1
            elif task["status"] == "completed":
                completed_tasks += 1
        
        return {
            "name": self.name,
            "type": "task_master",
            "total_tasks": len(self.tasks),
            "open_tasks": open_tasks,
            "completed_tasks": completed_tasks
        }
    
    def get_tools(self) -> Dict[str, callable]:
        """Get tools provided by this agent
        
        Returns:
            Dictionary of tool name to function
        """
        return {
            "create_task": self.create_task,
            "complete_task": self.complete_task,
            "update_task": self.update_task,
            "list_tasks": self.list_tasks,
            "get_task": self.get_task
        }


# Create global instance
_agent = Agent()

def create_task(title: str, assignee: str = "unassigned", 
               due_date: str = None, priority: str = "medium") -> Dict[str, Any]:
    """Create a task using the global agent"""
    return _agent.create_task(title, assignee, due_date, priority)

def complete_task(task_id: str) -> Dict[str, Any]:
    """Complete a task using the global agent"""
    return _agent.complete_task(task_id)

def update_task(task_id: str, updates: Dict[str, Any]) -> Dict[str, Any]:
    """Update a task using the global agent"""
    return _agent.update_task(task_id, updates)

def list_tasks(assignee: str = None, status: str = None) -> Dict[str, Any]:
    """List tasks using the global agent"""
    return _agent.list_tasks(assignee, status)

def get_task(task_id: str) -> Dict[str, Any]:
    """Get a task using the global agent"""
    return _agent.get_task(task_id)

def get_agent() -> Agent:
    """Get the global agent instance"""
    return _agent 