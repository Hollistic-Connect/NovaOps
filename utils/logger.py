"""
NovaOps Unified Logging System
Handles logging for all NovaOps components
"""

import os
import logging
import logging.handlers
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any

# Create logs directory if it doesn't exist
LOGS_DIR = Path("logs")
LOGS_DIR.mkdir(exist_ok=True)

# Configure root logger
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),  # Console output
        logging.handlers.RotatingFileHandler(
            LOGS_DIR / "novaops.log",
            maxBytes=10_000_000,  # 10MB
            backupCount=5,
            encoding='utf-8'
        )
    ]
)

# Create component-specific loggers
def get_logger(name: str) -> logging.Logger:
    """Get a logger for a specific component"""
    logger = logging.getLogger(f"novaops.{name}")
    
    # Add component-specific file handler
    component_handler = logging.handlers.RotatingFileHandler(
        LOGS_DIR / f"{name}.log",
        maxBytes=5_000_000,  # 5MB
        backupCount=3,
        encoding='utf-8'
    )
    component_handler.setFormatter(
        logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    )
    logger.addHandler(component_handler)
    
    return logger

def setup_logging(level: str = None) -> logging.Logger:
    """Setup logging for the application"""
    # Get log level from environment or use default
    log_level = (level or os.getenv('LOG_LEVEL', 'INFO')).upper()
    
    # Create discord bot logger
    logger = get_logger('discord')
    logger.setLevel(getattr(logging, log_level))
    
    return logger

def log_command_usage(
    user_id: str,
    username: str,
    command: str,
    guild_id: Optional[str] = None,
    extra: Optional[Dict[str, Any]] = None
) -> None:
    """Log Discord command usage"""
    logger = logging.getLogger('novaops.discord.commands')
    
    log_data = {
        'timestamp': datetime.now().isoformat(),
        'user_id': user_id,
        'username': username,
        'command': command,
        'guild_id': guild_id
    }
    
    if extra:
        log_data.update(extra)
    
    logger.info(f"Command used: {command}", extra=log_data)

def log_error(
    component: str,
    error: Exception,
    context: Optional[Dict[str, Any]] = None
) -> None:
    """Log an error with context"""
    logger = logging.getLogger(f'novaops.{component}')
    
    error_data = {
        'timestamp': datetime.now().isoformat(),
        'error_type': type(error).__name__,
        'error_message': str(error)
    }
    
    if context:
        error_data['context'] = context
    
    logger.error(
        f"Error in {component}: {error}",
        extra=error_data,
        exc_info=True
    ) 