"""
NovaOps Discord Bot Logger
Handles logging for Discord bot operations
"""

import os
import json
import logging
import logging.handlers
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any

def setup_logging(level: str = None) -> logging.Logger:
    """Setup logging for the application"""
    # Get log level from environment or use default
    log_level = (level or os.getenv('LOG_LEVEL', 'INFO')).upper()
    
    # Configure root logger
    logging.basicConfig(
        level=getattr(logging, log_level),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),  # Console output
            logging.handlers.RotatingFileHandler(
                Path("logs") / "novaops.log",
                maxBytes=10_000_000,  # 10MB
                backupCount=5,
                encoding='utf-8'
            )
        ]
    )
    
    # Create logger
    logger = logging.getLogger('novaops.discord')
    return logger

# Initialize logger
logger = setup_logging()

# Ensure logs directory exists
logs_dir = Path("logs")
logs_dir.mkdir(parents=True, exist_ok=True)

def log_command_usage(
    user_id: str,
    username: str,
    command: str,
    guild_id: Optional[str] = None
) -> None:
    """Log Discord command usage"""
    try:
        # Create log entry
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'user_id': user_id,
            'username': username,
            'command': command,
            'guild_id': guild_id
        }
        
        # Save to daily command log
        command_log = logs_dir / f"commands_{datetime.now().strftime('%Y%m')}.log"
        with open(command_log, 'a', encoding='utf-8') as f:
            f.write(json.dumps(log_entry) + '\n')
            
        logger.info(f"Command used: {command} by {username}")
        
    except Exception as e:
        logger.error(f"Failed to log command usage: {e}")

def log_error(
    component: str,
    error: Exception,
    context: Optional[Dict[str, Any]] = None
) -> None:
    """Log Discord bot errors"""
    try:
        # Create error entry
        error_entry = {
            'timestamp': datetime.now().isoformat(),
            'component': component,
            'error': str(error),
            'error_type': error.__class__.__name__,
            'context': context or {}
        }
        
        # Save to error log
        error_log = logs_dir / f"errors_{datetime.now().strftime('%Y%m')}.log"
        with open(error_log, 'a', encoding='utf-8') as f:
            f.write(json.dumps(error_entry) + '\n')
            
        logger.error(f"Error in {component}: {error}")
        
    except Exception as e:
        logger.error(f"Failed to log error: {e}")

def setup_file_logging(component: str) -> None:
    """Setup file logging for a component"""
    try:
        # Create component log file
        log_file = logs_dir / f"{component}_{datetime.now().strftime('%Y%m%d')}.log"
        
        # Create file handler
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(
            logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        )
        
        # Add handler to logger
        component_logger = logging.getLogger(f'novaops.discord.{component}')
        component_logger.addHandler(file_handler)
        
    except Exception as e:
        logger.error(f"Failed to setup file logging for {component}: {e}")

def get_recent_logs(
    component: str,
    lines: int = 100,
    error_only: bool = False
) -> str:
    """Get recent logs for a component"""
    try:
        # Find most recent log file
        pattern = "errors_*.log" if error_only else f"{component}_*.log"
        log_files = sorted(logs_dir.glob(pattern), key=lambda x: x.stat().st_mtime, reverse=True)
        
        if not log_files:
            return "No logs found"
        
        # Read last N lines
        log_content = []
        with open(log_files[0], 'r', encoding='utf-8') as f:
            content = f.readlines()
            log_content = content[-lines:] if len(content) > lines else content
        
        return ''.join(log_content)
        
    except Exception as e:
        logger.error(f"Failed to get logs for {component}: {e}")
        return f"Error retrieving logs: {e}" 