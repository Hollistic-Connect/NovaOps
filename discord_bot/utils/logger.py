"""
NovaOps Discord Bot Logging Utility
"""

import logging
import sys
from pathlib import Path
from datetime import datetime

def setup_logging(level=logging.INFO):
    """Setup logging for the Discord bot"""
    
    # Create logs directory
    logs_dir = Path("logs")
    logs_dir.mkdir(exist_ok=True)
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    
    # File handler
    log_file = logs_dir / f"discord_bot_{datetime.now().strftime('%Y%m%d')}.log"
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    
    # Setup root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)
    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)
    
    # Setup nextcord logger
    nextcord_logger = logging.getLogger('nextcord')
    nextcord_logger.setLevel(logging.WARNING)
    
    # Setup our logger
    logger = logging.getLogger('novaops.discord')
    logger.setLevel(level)
    
    return logger

def log_command_usage(user_id: str, username: str, command: str, guild_id: str = None):
    """Log command usage for analytics"""
    logger = logging.getLogger('novaops.discord.commands')
    
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "user_id": user_id,
        "username": username,
        "command": command,
        "guild_id": guild_id
    }
    
    logger.info(f"COMMAND_USED: {log_entry}")
    
    # Also save to command log file
    logs_dir = Path("logs")
    command_log = logs_dir / f"commands_{datetime.now().strftime('%Y%m')}.log"
    
    with open(command_log, 'a', encoding='utf-8') as f:
        f.write(f"{datetime.now().isoformat()} | {username} ({user_id}) | {command} | Guild: {guild_id}\n")

def log_error(component: str, error: Exception, context: dict = None):
    """Log errors with context"""
    logger = logging.getLogger(f'novaops.discord.{component}')
    
    error_msg = f"ERROR in {component}: {str(error)}"
    if context:
        error_msg += f" | Context: {context}"
    
    logger.error(error_msg)
    
    # Save to error log
    logs_dir = Path("logs")
    error_log = logs_dir / f"errors_{datetime.now().strftime('%Y%m')}.log"
    
    with open(error_log, 'a', encoding='utf-8') as f:
        f.write(f"{datetime.now().isoformat()} | {component} | {str(error)} | {context}\n") 