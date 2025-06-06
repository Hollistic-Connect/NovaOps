"""
NovaOps Discord Integration

This module handles integration with Discord using nextcord.
It provides:
- Discord bot for NovaOps control
- Command handlers for agent interaction
- Event notifications from NovaOps
"""

import os
import sys
import logging
from pathlib import Path

# Configure logging
logger = logging.getLogger("novaops.discord")

# Add the parent directory to Python path to allow imports
discord_dir = os.path.dirname(os.path.abspath(__file__))
novaops_dir = os.path.dirname(discord_dir)
root_dir = os.path.dirname(novaops_dir)
sys.path.insert(0, root_dir)

try:
    # Import from core directory
    from core import brain
    from agents import ai_monitor, app_health, bug_tracker, task_master
    from memory import logger as memory_logger
    
    BOT_INITIALIZED = False
    logger.info("Discord module loaded successfully")
except ImportError as e:
    logger.error(f"Failed to import core modules: {str(e)}")
    BOT_INITIALIZED = False

# Import the Discord client
from .client import *

# Export key components
__all__ = [
    'NovaOpsBot',
    'create_bot',
    'run_bot'
] 