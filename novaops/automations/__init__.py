"""
NovaOps Automation System

This module contains scheduled tasks and automation workflows for NovaOps.
"""

import os
import sys
import logging
from pathlib import Path

# Configure logging
logger = logging.getLogger("novaops.automations")

# Add parent directory to Python path for imports
automations_dir = os.path.dirname(os.path.abspath(__file__))
novaops_dir = os.path.dirname(automations_dir)
root_dir = os.path.dirname(novaops_dir)
sys.path.insert(0, root_dir)

# Import automation components
from .scheduler import Scheduler, scheduler_instance
from .daily_report import generate_daily_report
from .bug_sync import sync_bugs

# Default scheduler instance
scheduler = scheduler_instance

# Export key components
__all__ = [
    'daily_report',
    'bug_sync',
    'scheduler'
]

# Functions to start/stop the scheduler
def start_scheduler():
    """Start the automation scheduler"""
    scheduler.start()

def stop_scheduler():
    """Stop the automation scheduler"""
    scheduler.stop() 