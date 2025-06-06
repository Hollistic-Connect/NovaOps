"""
Configuration file for the Discord bot.
Load sensitive data from environment variables.
"""
import os
import logging
from typing import List, Optional
from pathlib import Path

# Configure logging
logger = logging.getLogger('novaops.config')

class Config:
    """Configuration class for NovaOps Discord Bot"""
    
    def __init__(self):
        """Initialize configuration"""
        # Try to load environment variables from .env
        try:
            from dotenv import load_dotenv
            env_file = Path('.env')
            if env_file.exists():
                load_dotenv(env_file)
                logger.info("✅ Loaded environment from .env file")
            else:
                logger.warning("⚠️ No .env file found, using system environment")
        except ImportError:
            logger.warning("⚠️ python-dotenv not installed, using system environment")
        
        self.load_config()
    
    def load_config(self):
        """Load configuration from environment variables"""
        # Discord Configuration
        self.DISCORD_TOKEN = self._get_required_env('DISCORD_TOKEN', "Discord bot token is required")
        self.GUILD_IDS = self._parse_guild_ids(os.getenv('GUILD_IDS', ''))
        self.APPLICATION_ID = self._parse_int_env('APPLICATION_ID')
        
        # Mistral Configuration
        self.MISTRAL_API_URL = os.getenv('MISTRAL_API_URL', 'http://localhost:11434/api/generate')
        self.MISTRAL_MODEL = os.getenv('MISTRAL_MODEL', 'mistral:7b')
        
        # Voice and Logging
        self.VOICE_ENABLED = os.getenv('VOICE_ENABLED', 'true').lower() == 'true'
        self.LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
        
        # Validate configuration
        self._validate_config()
    
    def _get_required_env(self, key: str, message: str) -> str:
        """Get a required environment variable"""
        value = os.getenv(key)
        if not value:
            raise ValueError(f"Missing required environment variable {key}: {message}")
        return value
    
    def _parse_int_env(self, key: str, default: Optional[int] = None) -> Optional[int]:
        """Parse an integer environment variable"""
        value = os.getenv(key)
        if not value:
            return default
        try:
            return int(value)
        except ValueError:
            logger.warning(f"⚠️ Invalid integer value for {key}: {value}")
            return default
    
    def _parse_guild_ids(self, guild_ids_str: str) -> List[int]:
        """Parse guild IDs from environment variable"""
        if not guild_ids_str:
            return []
        
        guild_ids = []
        for guild_id in guild_ids_str.split(','):
            try:
                if guild_id.strip():
                    guild_ids.append(int(guild_id.strip()))
            except ValueError:
                logger.warning(f"⚠️ Invalid guild ID: {guild_id}")
        return guild_ids
    
    def _validate_config(self):
        """Validate the loaded configuration"""
        # Validate Discord token format
        if not self.DISCORD_TOKEN or len(self.DISCORD_TOKEN.split('.')) != 3:
            logger.warning("⚠️ Discord token format appears invalid")
        
        # Validate guild IDs
        if self.GUILD_IDS:
            logger.info(f"✅ Configured for specific guilds: {self.GUILD_IDS}")
        else:
            logger.info("ℹ️ No guild IDs specified, commands will be registered globally")
        
        # Validate application ID
        if not self.APPLICATION_ID:
            logger.warning("⚠️ No application ID specified")
        
        # Validate Mistral configuration
        if 'localhost' in self.MISTRAL_API_URL:
            logger.info("ℹ️ Using local Mistral API endpoint")
        
        # Log configuration summary
        logger.info("✅ Configuration loaded successfully")
        logger.debug(f"Log level: {self.LOG_LEVEL}")
        logger.debug(f"Voice enabled: {self.VOICE_ENABLED}")

# Bot Configuration
DEFAULT_PREFIX = '!'

# Colors for embeds
COLORS = {
    'SUCCESS': 0x2ecc71,  # Green
    'ERROR': 0xe74c3c,    # Red
    'INFO': 0x3498db,     # Blue
    'WARNING': 0xf1c40f   # Yellow
}

# Emoji mappings
EMOJIS = {
    'SUCCESS': '✅',
    'ERROR': '❌',
    'INFO': 'ℹ️',
    'WARNING': '⚠️'
}

# Command Categories
CATEGORIES = [
    'General',
    'Admin',
    'Moderation',
    'Fun',
    'Utility'
]

# Logging Configuration
LOGGING_CONFIG = {
    'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    'level': logging.INFO  # Default level, will be overridden by LOG_LEVEL env var
}