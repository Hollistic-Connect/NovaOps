"""
NovaOps Agents Module

This package contains specialized AI agents for NovaOps:
- AI Monitor: Tracks OpenAI/ANONOVA API status and errors
- App Health: Monitors application infrastructure 
- Bug Tracker: Manages GitHub issues and error logs
- Task Master: Handles task creation and management
- LLC Manager: Manages business entities and financials
- Campaign Intelligence: Handles marketing campaigns and content
- Legal Document Manager: Manages legal documents with version control
"""

import logging

# Configure logging
logger = logging.getLogger('novaops.agents')

# Import agents
from . import ai_monitor
from . import app_health
from . import bug_tracker
from . import task_master
from . import llc_manager
from . import campaign_intelligence
from . import legal_document_manager

# Export key components
__all__ = [
    'ai_monitor',
    'app_health',
    'bug_tracker',
    'task_master',
    'llc_manager',
    'campaign_intelligence',
    'legal_document_manager'
] 