"""
Configuration file for the Discord bot.
Load sensitive data from environment variables.
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Configuration class for NovaOps Discord Bot"""
    
    def __init__(self):
        """Initialize configuration"""
        self.load_config()
    
    def load_config(self):
        """Load configuration from environment variables"""
        # Discord Configuration
        self.DISCORD_TOKEN = os.getenv('DISCORD_TOKEN')
        self.GUILD_IDS = self._parse_guild_ids(os.getenv('GUILD_IDS', ''))
        self.APPLICATION_ID = int(os.getenv('APPLICATION_ID', 0)) if os.getenv('APPLICATION_ID') else None
        
        # Mistral Configuration
        self.MISTRAL_API_URL = os.getenv('MISTRAL_API_URL', 'http://localhost:11434/api/generate')
        self.MISTRAL_MODEL = os.getenv('MISTRAL_MODEL', 'mistral:7b')
        
        # Voice and Logging
        self.VOICE_ENABLED = os.getenv('VOICE_ENABLED', 'true').lower() == 'true'
        self.LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
        
        # Validate critical settings
        if not self.DISCORD_TOKEN:
            raise ValueError("DISCORD_TOKEN is required in .env file")
    
    def _parse_guild_ids(self, guild_ids_str: str) -> list:
        """Parse guild IDs from environment variable"""
        if not guild_ids_str:
            return []
        
        try:
            return [int(guild_id.strip()) for guild_id in guild_ids_str.split(',') if guild_id.strip()]
        except ValueError:
            return []

# Legacy compatibility - these will be created when Config is imported
_config = Config()

# Bot Configuration  
DISCORD_TOKEN = _config.DISCORD_TOKEN
GUILD_ID = _config.GUILD_IDS[0] if _config.GUILD_IDS else 0
APPLICATION_ID = _config.APPLICATION_ID or 0
GUILD_IDS = _config.GUILD_IDS

# Command Prefixes
DEFAULT_PREFIX = '!'

# Colors
COLORS = {
    'SUCCESS': 0x2ecc71,  # Green
    'ERROR': 0xe74c3c,    # Red
    'INFO': 0x3498db,     # Blue
    'WARNING': 0xf1c40f   # Yellow
}

# Emoji IDs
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
    'level': _config.LOG_LEVEL
}