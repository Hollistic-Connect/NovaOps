#!/usr/bin/env python3
"""
NovaOps Startup Script
Handles initialization and startup of all NovaOps systems
"""

import os
import sys
import asyncio
import logging
import logging.handlers
from pathlib import Path
from typing import List, Dict, Any

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Configure logging
LOGS_DIR = Path("logs")
LOGS_DIR.mkdir(exist_ok=True)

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
                LOGS_DIR / "novaops.log",
                maxBytes=10_000_000,  # 10MB
                backupCount=5,
                encoding='utf-8'
            )
        ]
    )
    
    # Create startup logger
    logger = logging.getLogger('novaops.startup')
    return logger

# Initialize logging
logger = setup_logging()

from config import Config
from bot import NovaOpsBot

class NovaOpsStartup:
    """Handles NovaOps system startup"""
    
    def __init__(self):
        self.config = None
        self.bot = None
        self.brain = None
        self.required_dirs = [
            'logs',
            'data',
            'data/tasks',
            'data/meetings',
            'data/memory',
            'models',
            'backups',
            'novaops_data'
        ]
        self.required_env_vars = [
            'DISCORD_TOKEN',
            'MISTRAL_API_URL',
            'MISTRAL_MODEL',
            'SUPABASE_URL',
            'SUPABASE_ANON_KEY',
            'NOTION_TOKEN',
            'NOTION_DATABASE_ID'
        ]
        self.optional_env_vars = [
            'OPENAI_API_KEY',
            'ANTHROPIC_API_KEY',
            'GOOGLE_APPLICATION_CREDENTIALS'
        ]
        self.systems = {}
    
    async def check_environment(self) -> bool:
        """Check if all required environment variables are set"""
        logger.info("🔍 Checking environment variables...")
        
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
        
        # Check required vars
        missing_vars = [
            var for var in self.required_env_vars
            if not os.getenv(var)
        ]
        
        if missing_vars:
            logger.error("❌ Missing required environment variables:")
            for var in missing_vars:
                logger.error(f"   - {var}")
            return False
        
        # Check optional vars
        missing_optional = [
            var for var in self.optional_env_vars
            if not os.getenv(var)
        ]
        
        if missing_optional:
            logger.warning("⚠️ Some optional environment variables are not set:")
            for var in missing_optional:
                logger.warning(f"   - {var}")
        
        logger.info("✅ All required environment variables are set")
        return True
    
    def setup_directories(self) -> bool:
        """Create required directories if they don't exist"""
        logger.info("📁 Setting up directories...")
        
        try:
            for dir_path in self.required_dirs:
                path = Path(dir_path)
                path.mkdir(parents=True, exist_ok=True)
                logger.info(f"✅ Ensured directory exists: {dir_path}")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to create directories: {e}")
            logger.exception(e)
            return False
    
    async def check_core_modules(self) -> bool:
        """Check if all required core modules are available"""
        logger.info("🔍 Checking core modules...")
        
        required_modules = [
            'core.brain',
            'core.task_manager',
            'core.llm',
            'core.memory',
            'core.hallucination_manager',
            'core.decision_engine',
            'core.security',
            'core.diagnostics_engine'
        ]
        
        missing_modules = []
        for module in required_modules:
            try:
                __import__(module)
                logger.info(f"✅ Found module: {module}")
            except ImportError as e:
                logger.error(f"❌ Missing module: {module}")
                logger.error(f"   Error: {e}")
                missing_modules.append(module)
        
        if missing_modules:
            logger.error("❌ Some core modules are missing!")
            return False
        
        logger.info("✅ All core modules are available")
        return True
    
    def check_dependencies(self) -> bool:
        """Check if all required Python packages are installed"""
        logger.info("📦 Checking dependencies...")
        
        required_packages = [
            'nextcord',
            'python-dotenv',
            'aiohttp',
            'aiofiles',
            'supabase',
            'notion-client',
            'numpy',
            'scipy',
            'sounddevice',
            'soundfile'
        ]
        
        missing_packages = []
        for package in required_packages:
            try:
                __import__(package.replace('-', '_'))
                logger.info(f"✅ Found package: {package}")
            except ImportError:
                logger.error(f"❌ Missing package: {package}")
                missing_packages.append(package)
        
        if missing_packages:
            logger.error("❌ Some required packages are missing!")
            logger.error("   Run: pip install -r requirements.txt")
            return False
        
        logger.info("✅ All required packages are installed")
        return True
    
    async def initialize_brain(self) -> bool:
        """Initialize the NovaOps brain"""
        logger.info("🧠 Initializing NovaOps brain...")
        
        try:
            from core.brain import get_novaops_brain
            self.brain = await get_novaops_brain()
            await self.brain.start_automation_scheduler()
            logger.info("✅ Brain initialized successfully")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to initialize brain: {e}")
            logger.exception(e)
            return False
    
    async def initialize_bot(self) -> bool:
        """Initialize the Discord bot"""
        logger.info("🤖 Initializing Discord bot...")
        
        try:
            # Load config
            self.config = Config()
            
            # Create bot instance
            self.bot = NovaOpsBot()
            
            # Validate token
            if not self.bot.config.DISCORD_TOKEN:
                logger.error("❌ No Discord token found!")
                return False
            
            logger.info("✅ Bot initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize bot: {e}")
            logger.exception(e)
            return False
    
    async def start_systems(self) -> None:
        """Start all NovaOps systems"""
        logger.info("🚀 Starting NovaOps systems...")
        
        try:
            # Start brain first
            if not await self.initialize_brain():
                logger.error("❌ Failed to start brain!")
                return
            
            # Start Discord bot
            if not await self.initialize_bot():
                logger.error("❌ Failed to start Discord bot!")
                return
            
            # Start the bot (this will block until shutdown)
            logger.info("🔄 Connecting to Discord...")
            await self.bot.start(self.bot.config.DISCORD_TOKEN)
            
        except Exception as e:
            logger.error(f"❌ Failed to start systems: {e}")
            logger.exception(e)
            raise
    
    async def shutdown(self) -> None:
        """Shutdown all NovaOps systems"""
        logger.info("🛑 Shutting down NovaOps systems...")
        
        try:
            # Stop brain automations
            if self.brain:
                await self.brain.stop_automation_scheduler()
            
            # Close Discord bot
            if self.bot:
                await self.bot.close()
            
            logger.info("✅ All systems shut down successfully")
        except Exception as e:
            logger.error(f"❌ Error during shutdown: {e}")
            logger.exception(e)
    
    async def start(self) -> None:
        """Start the NovaOps system"""
        logger.info("🚀 Starting NovaOps system...")
        
        # Run startup checks
        checks = [
            self.check_dependencies(),
            self.setup_directories(),
            await self.check_environment(),
            await self.check_core_modules()
        ]
        
        if not all(checks):
            logger.error("❌ Startup checks failed!")
            sys.exit(1)
        
        # Start all systems
        try:
            await self.start_systems()
        except Exception as e:
            logger.error(f"❌ Failed to start NovaOps: {e}")
            logger.exception(e)
            sys.exit(1)
        finally:
            await self.shutdown()

async def main():
    """Main entry point"""
    try:
        startup = NovaOpsStartup()
        await startup.start()
    except KeyboardInterrupt:
        logger.info("👋 Shutting down NovaOps system...")
    except Exception as e:
        logger.error(f"❌ Unexpected error: {e}")
        logger.exception(e)
        sys.exit(1)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Goodbye!") 