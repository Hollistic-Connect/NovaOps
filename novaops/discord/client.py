"""
NovaOps Discord Client

This module provides the Discord bot interface for NovaOps:
- Connects to Discord using nextcord
- Loads commands and cogs
- Handles interactions with NovaOps brain
"""

import os
import sys
import json
import logging
import asyncio
import traceback
from typing import Dict, Any, List, Optional, Union
from pathlib import Path

# Configure logging
logger = logging.getLogger("novaops.discord.client")

# Check if nextcord is installed
try:
    import nextcord
    from nextcord.ext import commands
    NEXTCORD_AVAILABLE = True
except ImportError:
    logger.error("nextcord library not found. Please install it with: pip install nextcord")
    NEXTCORD_AVAILABLE = False

# Get the root path of the project
ROOT_DIR = Path(__file__).parent.parent.parent

# Add the root directory to Python path
sys.path.append(str(ROOT_DIR))

# Import NovaOps core components
try:
    from core import brain
    from core import llm
except ImportError as e:
    logger.error(f"Failed to import core modules: {str(e)}")
    sys.exit(1)

# Bot instance
BOT = None

class NovaOpsBot(commands.Bot):
    """NovaOps Discord Bot"""
    
    def __init__(self, token=None, **kwargs):
        """Initialize the bot
        
        Args:
            token: Discord bot token (default: from env var DISCORD_TOKEN)
            **kwargs: Additional arguments for nextcord.ext.commands.Bot
        """
        intents = nextcord.Intents.default()
        intents.message_content = True
        
        super().__init__(
            command_prefix="!nova ",
            intents=intents,
            **kwargs
        )
        
        self.token = token or os.environ.get("DISCORD_TOKEN")
        if not self.token:
            logger.warning("No Discord token provided. Set DISCORD_TOKEN env var or pass to constructor")
        
        # Register event handlers
        self.add_event_handlers()
    
    def add_event_handlers(self):
        """Register event handlers"""
        
        @self.event
        async def on_ready():
            logger.info(f"Bot connected as {self.user.name} (ID: {self.user.id})")
            activity = nextcord.Activity(
                type=nextcord.ActivityType.watching,
                name="MystiConnect systems"
            )
            await self.change_presence(activity=activity)
        
        @self.event
        async def on_command_error(ctx, error):
            if isinstance(error, commands.CommandNotFound):
                await ctx.send("Command not found. Try `!nova help` for a list of commands.")
            else:
                logger.error(f"Command error: {str(error)}")
                tb = ''.join(traceback.format_exception(type(error), error, error.__traceback__))
                logger.debug(f"Command error traceback: {tb}")
                await ctx.send(f"Error executing command: {str(error)}")
    
    def load_cogs(self):
        """Load command cogs"""
        try:
            # Get the cogs directory
            cogs_dir = Path(__file__).parent / "cogs"
            if not cogs_dir.exists():
                logger.warning(f"Cogs directory not found at {cogs_dir}")
                return
            
            # Load all .py files in the cogs directory
            for cog_file in cogs_dir.glob("*.py"):
                if cog_file.name.startswith("_"):
                    continue
                
                cog_name = f"discord_bot.cogs.{cog_file.stem}"
                try:
                    self.load_extension(cog_name)
                    logger.info(f"Loaded cog: {cog_name}")
                except Exception as e:
                    logger.error(f"Failed to load cog {cog_name}: {str(e)}")
        except Exception as e:
            logger.error(f"Failed to load cogs: {str(e)}")
    
    async def run_bot(self):
        """Run the bot asynchronously"""
        if not self.token:
            logger.error("Cannot run bot: No Discord token provided")
            return
        
        try:
            await self.start(self.token)
        except Exception as e:
            logger.error(f"Failed to start bot: {str(e)}")
    
    def run_sync(self):
        """Run the bot synchronously"""
        if not self.token:
            logger.error("Cannot run bot: No Discord token provided")
            return
        
        try:
            self.run(self.token)
        except Exception as e:
            logger.error(f"Failed to start bot: {str(e)}")

def create_bot(token=None, **kwargs) -> Optional[NovaOpsBot]:
    """Create a new NovaOps Discord bot
    
    Args:
        token: Discord bot token (default: from env var DISCORD_TOKEN)
        **kwargs: Additional arguments for nextcord.ext.commands.Bot
        
    Returns:
        NovaOpsBot instance or None if nextcord is not available
    """
    global BOT
    
    if not NEXTCORD_AVAILABLE:
        logger.error("Cannot create bot: nextcord library not available")
        return None
    
    BOT = NovaOpsBot(token=token, **kwargs)
    BOT.load_cogs()
    return BOT

def get_bot() -> Optional[NovaOpsBot]:
    """Get the global bot instance
    
    Returns:
        NovaOpsBot instance or None if not created
    """
    return BOT

def start_bot(token=None, **kwargs):
    """Start the NovaOps Discord bot
    
    Args:
        token: Discord bot token (default: from env var DISCORD_TOKEN)
        **kwargs: Additional arguments for nextcord.ext.commands.Bot
    """
    if not NEXTCORD_AVAILABLE:
        logger.error("Cannot start bot: nextcord library not available")
        return
    
    bot = get_bot() or create_bot(token=token, **kwargs)
    if bot:
        bot.run_sync()
    else:
        logger.error("Failed to create Discord bot")

def run_bot(token: str = None, prefix: str = "!"):
    """Create and run a NovaOps Discord bot"""
    bot = create_bot(token=token, prefix=prefix)
    bot.run()

if __name__ == "__main__":
    # Configure logging for direct execution
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Get token from environment
    token = os.environ.get("DISCORD_TOKEN", "")
    
    # Run the bot
    start_bot(token=token) 