"""
NovaOps Daily Report Generator

Generates daily summary reports of system status and activities.
"""

import os
import sys
import logging
import datetime
from pathlib import Path
from typing import Dict, Any, Optional

# Configure logging
logger = logging.getLogger("novaops.automations.daily_report")

# Add the parent directory to path for imports
daily_report_dir = os.path.dirname(os.path.abspath(__file__))
novaops_dir = os.path.dirname(daily_report_dir)
root_dir = os.path.dirname(novaops_dir)
sys.path.insert(0, root_dir)

try:
    # Import NovaOps components using relative paths
    from core import brain
    from memory import logger as memory_logger
    from agents import ai_monitor, app_health, bug_tracker, task_master
    from integrations import email_client, slack_client
except ImportError as e:
    logger.error(f"Failed to import NovaOps components: {str(e)}")

def generate_daily_report() -> Dict[str, Any]:
    """Generate a daily system report
    
    Returns:
        Report data dictionary
    """
    logger.info("Generating daily report")
    
    # Get current datetime
    now = datetime.datetime.now()
    
    # Initialize report structure
    report = {
        "timestamp": now.isoformat(),
        "date": now.strftime("%Y-%m-%d"),
        "title": f"NovaOps Daily Report - {now.strftime('%Y-%m-%d')}",
        "summary": "System functioning normally",
        "sections": [],
        "status": "normal"
    }
    
    # Add system status section
    try:
        status_data = brain.get_status()
        
        status_section = {
            "title": "System Status",
            "items": []
        }
        
        # Add agent statuses
        for agent_name, agent_status in status_data.get("agents", {}).items():
            status_section["items"].append({
                "name": agent_name.replace("_", " ").title(),
                "status": agent_status.get("status", "unknown"),
                "details": agent_status.get("details", "No details available")
            })
        
        report["sections"].append(status_section)
    except Exception as e:
        logger.error(f"Failed to get system status for report: {str(e)}")
    
    # Add active tasks section
    try:
        tasks_data = task_master.list_tasks(status="open")
        
        tasks_section = {
            "title": "Active Tasks",
            "items": []
        }
        
        # Add tasks
        for task in tasks_data.get("tasks", []):
            tasks_section["items"].append({
                "name": task.get("title", "Unnamed Task"),
                "status": task.get("status", "unknown"),
                "priority": task.get("priority", "medium"),
                "assignee": task.get("assignee", "Unassigned")
            })
        
        report["sections"].append(tasks_section)
    except Exception as e:
        logger.error(f"Failed to get tasks for report: {str(e)}")
    
    # Add open bugs section
    try:
        bugs_data = bug_tracker.list_bugs()
        
        bugs_section = {
            "title": "Open Bugs",
            "items": []
        }
        
        # Add bugs from each repository
        for repo_id, repo_data in bugs_data.get("repositories", {}).items():
            for bug in repo_data.get("open_issues", []):
                bugs_section["items"].append({
                    "name": bug.get("title", "Unnamed Bug"),
                    "id": bug.get("id", "unknown"),
                    "repository": repo_id,
                    "priority": bug.get("priority", "medium")
                })
        
        report["sections"].append(bugs_section)
    except Exception as e:
        logger.error(f"Failed to get bugs for report: {str(e)}")
    
    # Log the report generation
    try:
        memory_logger.log_activity(
            "daily_report_generated",
            {"report_id": f"daily_{now.strftime('%Y%m%d')}"},
            user_id="system"
        )
    except Exception as e:
        logger.error(f"Failed to log report generation: {str(e)}")
    
    logger.info(f"Daily report generated with {len(report['sections'])} sections")
    return report

def send_report(report: Dict[str, Any], destination: str = "email") -> bool:
    """Send the daily report to the specified destination
    
    Args:
        report: The report data to send
        destination: Where to send the report (email, slack, etc.)
        
    Returns:
        bool: True if sent successfully
    """
    try:
        if destination == "email":
            # Send via email
            return email_client.send_report(report)
        elif destination == "slack":
            # Send via Slack
            return slack_client.send_report(report)
        else:
            logger.error(f"Unsupported destination: {destination}")
            return False
            
    except Exception as e:
        logger.error(f"Failed to send report: {e}")
        return False

def generate_and_send_report(destination: str = "email") -> bool:
    """Generate and send the daily report
    
    Args:
        destination: Where to send the report (email, slack, etc.)
        
    Returns:
        bool: True if successful
    """
    try:
        report = generate_daily_report()
        return send_report(report, destination)
    except Exception as e:
        logger.error(f"Failed to generate and send report: {e}")
        return False

if __name__ == "__main__":
    # When run directly, generate and save report to file
    generate_and_send_report("file") 