"""
NovaOps Notion Integration
Handles connections and operations with Notion for task management and knowledge base
"""

import os
import json
import logging
import asyncio
import re
from typing import Dict, List, Optional, Any, Union
from datetime import datetime
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('novaops.notion')

class NotionConnector:
    """Core Notion integration for NovaOps"""
    
    def __init__(self, token: Optional[str] = None, database_id: Optional[str] = None):
        """Initialize Notion connector"""
        self.token = token or os.environ.get("NOTION_TOKEN")
        self.database_id = database_id or os.environ.get("NOTION_DATABASE_ID")
        self.client = None
        self.connected = False
        self.last_error = None
        
        # Try to connect if credentials available
        if self.token:
            try:
                from notion_client import Client
                self.client = Client(auth=self.token)
                self.connected = True
                logger.info("Notion connection established")
            except ImportError:
                self.last_error = "notion_client package not installed"
                logger.error("notion_client package not installed. Please install with: pip install notion-client")
            except Exception as e:
                self.last_error = str(e)
                logger.error(f"Failed to initialize Notion connection: {str(e)}")
    
    def test_connection(self) -> bool:
        """Test the connection to Notion"""
        if not self.client:
            return False
        
        try:
            # Fetch user information as a simple test
            self.client.users.me()
            self.connected = True
            return True
        except Exception as e:
            self.last_error = str(e)
            logger.error(f"Failed to connect to Notion: {str(e)}")
            self.connected = False
            return False
    
    def get_databases(self) -> List[Dict[str, Any]]:
        """Get list of accessible Notion databases"""
        if not self.connected:
            logger.error("Not connected to Notion")
            return []
        
        try:
            response = self.client.search(filter={"object": "database"})
            return response.get("results", [])
        except Exception as e:
            self.last_error = str(e)
            logger.error(f"Failed to get databases: {str(e)}")
            return []
    
    def create_task(self, task_data: Dict[str, Any]) -> Optional[str]:
        """Create a task in Notion database"""
        if not self.connected or not self.database_id:
            logger.error("Not connected to Notion or database_id not set")
            return None
        
        try:
            # Convert task data to Notion properties format
            properties = self._convert_to_notion_properties(task_data)
            
            # Create the page in the database
            response = self.client.pages.create(
                parent={"database_id": self.database_id},
                properties=properties
            )
            
            notion_id = response.get("id")
            logger.info(f"Created Notion task: {notion_id}")
            return notion_id
        except Exception as e:
            self.last_error = str(e)
            logger.error(f"Failed to create Notion task: {str(e)}")
            return None
    
    def update_task(self, notion_id: str, task_data: Dict[str, Any]) -> bool:
        """Update a task in Notion database"""
        if not self.connected:
            logger.error("Not connected to Notion")
            return False
        
        try:
            # Convert task data to Notion properties format
            properties = self._convert_to_notion_properties(task_data)
            
            # Update the page
            self.client.pages.update(
                page_id=notion_id,
                properties=properties
            )
            
            logger.info(f"Updated Notion task: {notion_id}")
            return True
        except Exception as e:
            self.last_error = str(e)
            logger.error(f"Failed to update Notion task: {str(e)}")
            return False
    
    def delete_task(self, notion_id: str) -> bool:
        """Archive a task in Notion (Notion doesn't allow true deletion via API)"""
        if not self.connected:
            logger.error("Not connected to Notion")
            return False
        
        try:
            # Archive the page instead of deleting
            self.client.pages.update(
                page_id=notion_id,
                archived=True
            )
            
            logger.info(f"Archived Notion task: {notion_id}")
            return True
        except Exception as e:
            self.last_error = str(e)
            logger.error(f"Failed to archive Notion task: {str(e)}")
            return False
    
    def get_tasks(self, filter_criteria: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Get tasks from Notion database with optional filtering"""
        if not self.connected or not self.database_id:
            logger.error("Not connected to Notion or database_id not set")
            return []
        
        try:
            # Prepare query parameters
            params = {"database_id": self.database_id}
            
            # Add filter if provided
            if filter_criteria:
                notion_filter = self._convert_to_notion_filter(filter_criteria)
                if notion_filter:
                    params["filter"] = notion_filter
            
            # Query the database
            response = self.client.databases.query(**params)
            results = response.get("results", [])
            
            # Convert Notion format to standard task format
            tasks = [self._convert_from_notion_properties(page) for page in results]
            
            logger.info(f"Retrieved {len(tasks)} tasks from Notion")
            return tasks
        except Exception as e:
            self.last_error = str(e)
            logger.error(f"Failed to get Notion tasks: {str(e)}")
            return []
    
    def get_task(self, notion_id: str) -> Optional[Dict[str, Any]]:
        """Get a single task from Notion by ID"""
        if not self.connected:
            logger.error("Not connected to Notion")
            return None
        
        try:
            page = self.client.pages.retrieve(page_id=notion_id)
            task = self._convert_from_notion_properties(page)
            return task
        except Exception as e:
            self.last_error = str(e)
            logger.error(f"Failed to get Notion task {notion_id}: {str(e)}")
            return None
    
    def create_database(self, name: str, description: str = "") -> Optional[str]:
        """Create a new task database in Notion"""
        if not self.connected:
            logger.error("Not connected to Notion")
            return None
        
        try:
            # Get user's workspace ID by fetching current user
            user = self.client.users.me()
            workspace_id = user.get("workspace_id")
            
            if not workspace_id:
                logger.error("Could not determine workspace ID")
                return None
            
            # Create database with task properties
            response = self.client.databases.create(
                parent={"type": "workspace", "workspace": True},
                title=[{"type": "text", "text": {"content": name}}],
                description=[{"type": "text", "text": {"content": description}}],
                properties={
                    "Title": {"title": {}},
                    "Status": {
                        "select": {
                            "options": [
                                {"name": "Pending", "color": "yellow"},
                                {"name": "In Progress", "color": "blue"},
                                {"name": "Completed", "color": "green"},
                                {"name": "Blocked", "color": "red"},
                                {"name": "Cancelled", "color": "gray"},
                                {"name": "Overdue", "color": "orange"}
                            ]
                        }
                    },
                    "Priority": {
                        "select": {
                            "options": [
                                {"name": "Critical", "color": "red"},
                                {"name": "High", "color": "orange"},
                                {"name": "Medium", "color": "yellow"},
                                {"name": "Low", "color": "blue"},
                                {"name": "Backlog", "color": "gray"}
                            ]
                        }
                    },
                    "Due Date": {"date": {}},
                    "Assigned To": {"rich_text": {}},
                    "Tags": {"multi_select": {}},
                    "Description": {"rich_text": {}},
                    "Task ID": {"rich_text": {}},
                    "Project": {"rich_text": {}},
                    "Created At": {"date": {}},
                    "Updated At": {"date": {}}
                }
            )
            
            new_db_id = response.get("id")
            logger.info(f"Created Notion database: {new_db_id}")
            return new_db_id
        except Exception as e:
            self.last_error = str(e)
            logger.error(f"Failed to create Notion database: {str(e)}")
            return None
    
    def get_block_content(self, block_id: str) -> List[Dict[str, Any]]:
        """Get content blocks for a Notion page or block"""
        if not self.connected:
            logger.error("Not connected to Notion")
            return []
        
        try:
            response = self.client.blocks.children.list(block_id=block_id)
            return response.get("results", [])
        except Exception as e:
            self.last_error = str(e)
            logger.error(f"Failed to get Notion block content: {str(e)}")
            return []
    
    def append_block_content(self, block_id: str, content_blocks: List[Dict[str, Any]]) -> bool:
        """Append content blocks to a Notion page or block"""
        if not self.connected:
            logger.error("Not connected to Notion")
            return False
        
        try:
            self.client.blocks.children.append(
                block_id=block_id,
                children=content_blocks
            )
            logger.info(f"Appended content to Notion block: {block_id}")
            return True
        except Exception as e:
            self.last_error = str(e)
            logger.error(f"Failed to append Notion block content: {str(e)}")
            return False
    
    def _convert_to_notion_properties(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """Convert standard task data to Notion properties format"""
        properties = {}
        
        # Title
        if "title" in task_data:
            properties["Title"] = {"title": [{"text": {"content": task_data["title"]}}]}
        
        # Status
        if "status" in task_data:
            status = task_data["status"]
            if isinstance(status, str):
                status = status.capitalize()  # Convert to Title Case for Notion
            properties["Status"] = {"select": {"name": status}}
        
        # Priority
        if "priority" in task_data:
            priority = task_data["priority"]
            if isinstance(priority, str):
                priority = priority.capitalize()  # Convert to Title Case for Notion
            properties["Priority"] = {"select": {"name": priority}}
        
        # Due Date
        if "due_date" in task_data and task_data["due_date"]:
            # Convert to ISO string if it's a datetime object
            due_date = task_data["due_date"]
            if not isinstance(due_date, str):
                due_date = due_date.isoformat()
            properties["Due Date"] = {"date": {"start": due_date}}
        
        # Assigned To
        if "assigned_to" in task_data:
            properties["Assigned To"] = {"rich_text": [{"text": {"content": str(task_data["assigned_to"])}}]}
        
        # Tags
        if "tags" in task_data and task_data["tags"]:
            tags = [{"name": tag} for tag in task_data["tags"]]
            properties["Tags"] = {"multi_select": tags}
        
        # Description
        if "description" in task_data:
            properties["Description"] = {"rich_text": [{"text": {"content": task_data["description"]}}]}
        
        # Task ID
        if "id" in task_data:
            properties["Task ID"] = {"rich_text": [{"text": {"content": task_data["id"]}}]}
        
        # Project
        if "project_id" in task_data and task_data["project_id"]:
            properties["Project"] = {"rich_text": [{"text": {"content": task_data["project_id"]}}]}
        
        # Created At
        if "created_at" in task_data and task_data["created_at"]:
            created_at = task_data["created_at"]
            if not isinstance(created_at, str):
                created_at = created_at.isoformat()
            properties["Created At"] = {"date": {"start": created_at}}
        
        # Updated At
        if "updated_at" in task_data and task_data["updated_at"]:
            updated_at = task_data["updated_at"]
            if not isinstance(updated_at, str):
                updated_at = updated_at.isoformat()
            properties["Updated At"] = {"date": {"start": updated_at}}
        
        return properties
    
    def _convert_from_notion_properties(self, page: Dict[str, Any]) -> Dict[str, Any]:
        """Convert Notion page properties to standard task data format"""
        task_data = {"notion_id": page.get("id")}
        properties = page.get("properties", {})
        
        # Title
        title_prop = properties.get("Title", {})
        title_content = title_prop.get("title", [{}])[0].get("text", {}).get("content", "") if title_prop.get("title") else ""
        task_data["title"] = title_content
        
        # Status
        status_prop = properties.get("Status", {})
        status_name = status_prop.get("select", {}).get("name", "") if status_prop.get("select") else ""
        task_data["status"] = status_name.lower() if status_name else "pending"
        
        # Priority
        priority_prop = properties.get("Priority", {})
        priority_name = priority_prop.get("select", {}).get("name", "") if priority_prop.get("select") else ""
        task_data["priority"] = priority_name.lower() if priority_name else "medium"
        
        # Due Date
        due_date_prop = properties.get("Due Date", {})
        due_date = due_date_prop.get("date", {}).get("start", "") if due_date_prop.get("date") else ""
        task_data["due_date"] = due_date
        
        # Assigned To
        assigned_to_prop = properties.get("Assigned To", {})
        assigned_to_content = ""
        if assigned_to_prop.get("rich_text"):
            assigned_to_content = "".join([text.get("text", {}).get("content", "") for text in assigned_to_prop.get("rich_text", [])])
        task_data["assigned_to"] = assigned_to_content
        
        # Tags
        tags_prop = properties.get("Tags", {})
        tags = [tag.get("name") for tag in tags_prop.get("multi_select", [])] if tags_prop.get("multi_select") else []
        task_data["tags"] = tags
        
        # Description
        desc_prop = properties.get("Description", {})
        desc_content = ""
        if desc_prop.get("rich_text"):
            desc_content = "".join([text.get("text", {}).get("content", "") for text in desc_prop.get("rich_text", [])])
        task_data["description"] = desc_content
        
        # Task ID
        task_id_prop = properties.get("Task ID", {})
        task_id_content = ""
        if task_id_prop.get("rich_text"):
            task_id_content = "".join([text.get("text", {}).get("content", "") for text in task_id_prop.get("rich_text", [])])
        task_data["id"] = task_id_content
        
        # Project
        project_prop = properties.get("Project", {})
        project_content = ""
        if project_prop.get("rich_text"):
            project_content = "".join([text.get("text", {}).get("content", "") for text in project_prop.get("rich_text", [])])
        task_data["project_id"] = project_content
        
        # Created At
        created_at_prop = properties.get("Created At", {})
        created_at = created_at_prop.get("date", {}).get("start", "") if created_at_prop.get("date") else ""
        task_data["created_at"] = created_at
        
        # Updated At
        updated_at_prop = properties.get("Updated At", {})
        updated_at = updated_at_prop.get("date", {}).get("start", "") if updated_at_prop.get("date") else ""
        task_data["updated_at"] = updated_at
        
        return task_data
    
    def _convert_to_notion_filter(self, filter_criteria: Dict[str, Any]) -> Dict[str, Any]:
        """Convert standard filter criteria to Notion filter format"""
        notion_filter = {}
        
        # Start with AND condition for multiple filters
        if len(filter_criteria) > 1:
            notion_filter["and"] = []
        
        for field, value in filter_criteria.items():
            condition = {}
            
            if field == "status":
                condition = {
                    "property": "Status",
                    "select": {
                        "equals": value.capitalize() if isinstance(value, str) else str(value)
                    }
                }
            elif field == "priority":
                condition = {
                    "property": "Priority",
                    "select": {
                        "equals": value.capitalize() if isinstance(value, str) else str(value)
                    }
                }
            elif field == "assigned_to":
                condition = {
                    "property": "Assigned To",
                    "rich_text": {
                        "contains": str(value)
                    }
                }
            elif field == "due_before":
                condition = {
                    "property": "Due Date",
                    "date": {
                        "before": value if isinstance(value, str) else value.isoformat()
                    }
                }
            elif field == "due_after":
                condition = {
                    "property": "Due Date",
                    "date": {
                        "after": value if isinstance(value, str) else value.isoformat()
                    }
                }
            elif field == "tag":
                condition = {
                    "property": "Tags",
                    "multi_select": {
                        "contains": str(value)
                    }
                }
            elif field == "project_id":
                condition = {
                    "property": "Project",
                    "rich_text": {
                        "contains": str(value)
                    }
                }
            
            if condition:
                if "and" in notion_filter:
                    notion_filter["and"].append(condition)
                else:
                    notion_filter = condition
        
        return notion_filter

# For backwards compatibility with task_manager.py
def get_notion_connector(token: Optional[str] = None, database_id: Optional[str] = None) -> NotionConnector:
    """Get a NotionConnector instance"""
    return NotionConnector(token, database_id)
