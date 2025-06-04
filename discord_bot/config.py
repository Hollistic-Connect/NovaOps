"""
NovaOps Discord Bot Configuration
Handles token loading and bot settings
"""

import os
import json
import logging
from pathlib import Path
from typing import List, Optional

logger = logging.getLogger(__name__)

class Config:
    """Configuration manager for NovaOps Discord bot"""
    
    def __init__(self):
        """Initialize configuration"""
        self.load_config()
    
    def load_config(self):
        """Load configuration from various sources"""
        # Try to load from .env file first
        self.load_env_file()
        
        # Try to find Discord token from multiple sources
        self.DISCORD_TOKEN = self._get_discord_token()
        
        # Guild IDs for faster command sync (optional)
        self.GUILD_IDS = self._get_guild_ids()
        
        # Other settings
        self.LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
        self.OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
        
        # Voice settings
        self.VOICE_ENABLED = os.getenv("VOICE_ENABLED", "true").lower() == "true"
        self.TRANSCRIPTION_MODEL = os.getenv("TRANSCRIPTION_MODEL", "base")
        
        # File paths
        self.LOGS_DIR = Path("logs")
        self.MEETING_LOGS_DIR = self.LOGS_DIR / "meeting_logs"
        self.TASK_LOGS_DIR = self.LOGS_DIR / "task_logs"
        
        # Create directories
        self.LOGS_DIR.mkdir(exist_ok=True)
        self.MEETING_LOGS_DIR.mkdir(exist_ok=True)
        self.TASK_LOGS_DIR.mkdir(exist_ok=True)
        
        logger.info(f"✅ Configuration loaded - Token: {'✓' if self.DISCORD_TOKEN else '✗'}")
    
    def load_env_file(self):
        """Load environment variables from .env file"""
        env_files = [
            Path(".env"),
            Path("../.env"),
            Path("../../.env")
        ]
        
        for env_file in env_files:
            if env_file.exists():
                logger.info(f"📄 Loading environment from {env_file}")
                with open(env_file, 'r') as f:
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith('#') and '=' in line:
                            key, value = line.split('=', 1)
                            os.environ[key.strip()] = value.strip().strip('"\'')
                return
    
    def _get_discord_token(self) -> Optional[str]:
        """Get Discord token from multiple sources"""
        # Try environment variable first
        token = os.getenv("DISCORD_TOKEN")
        if token:
            logger.info("📡 Discord token loaded from environment")
            return token
        
        # Try legacy NovaOps Discord settings
        settings_paths = [
            Path("../novaops-discord/utils/settings.json"),
            Path("novaops-discord/utils/settings.json"),
            Path("utils/settings.json")
        ]
        
        for settings_path in settings_paths:
            if settings_path.exists():
                try:
                    with open(settings_path, 'r') as f:
                        settings = json.load(f)
                        token = settings.get("discord", {}).get("token")
                        if token and token != "YOUR_DISCORD_TOKEN_HERE":
                            logger.info(f"📡 Discord token loaded from {settings_path}")
                            return token
                except Exception as e:
                    logger.warning(f"⚠️ Could not read {settings_path}: {e}")
        
        logger.warning("⚠️ No Discord token found!")
        return None
    
    def _get_guild_ids(self) -> List[int]:
        """Get guild IDs for faster command sync"""
        guild_ids_str = os.getenv("DISCORD_GUILD_IDS", "")
        if guild_ids_str:
            try:
                return [int(gid.strip()) for gid in guild_ids_str.split(",") if gid.strip()]
            except ValueError:
                logger.warning("⚠️ Invalid guild IDs format")
        return []
    
    def get_novaops_config(self) -> dict:
        """Get NovaOps system configuration"""
        try:
            # Try to import NovaOps config
            import sys
            from pathlib import Path
            
            # Add parent directories to path
            parent_dir = Path(__file__).parent.parent
            sys.path.insert(0, str(parent_dir))
            
            try:
                from config import Config as NovaOpsConfig
                return NovaOpsConfig().__dict__
            except ImportError:
                logger.warning("⚠️ Could not import NovaOps config")
                return {}
        except Exception as e:
            logger.warning(f"⚠️ Error getting NovaOps config: {e}")
            return {}
    
    def validate(self) -> bool:
        """Validate configuration"""
        if not self.DISCORD_TOKEN:
            logger.error("❌ Discord token is required!")
            return False
        
        if len(self.DISCORD_TOKEN) < 50:
            logger.error("❌ Discord token appears to be invalid (too short)")
            return False
        
        logger.info("✅ Configuration validation passed")
        return True 