"""
NovaOps Memory Module

This package manages persistent state and logging:
- Stores system state in JSON or database
- Logs all actions and events
- Provides memory management for agents
"""

import logging
import os
from pathlib import Path

# Configure logging
logger = logging.getLogger('novaops.memory')

# Ensure memory directory exists
os.makedirs(Path(__file__).parent, exist_ok=True)

# Import key components
from .logger import log_action, get_recent_actions, get_agent_actions

# Export key components
__all__ = [
    'log_action',
    'get_recent_actions',
    'get_agent_actions'
] 