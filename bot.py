#!/usr/bin/env python3
"""
NovaOps Discord Command Center
Main bot launcher and initialization
"""

import os
import sys
import asyncio
import logging
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

import nextcord
from nextcord.ext import commands

from config import Config
from discord_bot.utils.logger import setup_logging

# Setup logging
logger = setup_logging()

class NovaOpsBot(commands.Bot):
    """NovaOps Discord Command Center Bot"""
    
    def __init__(self):
        """Initialize the NovaOps bot"""
        # Setup intents with specific permissions
        intents = nextcord.Intents.default()
        intents.message_content = True
        intents.voice_states = True
        intents.guilds = True
        intents.guild_messages = True
        
        # Initialize bot
        super().__init__(
            command_prefix="!",  # Fallback prefix (we use slash commands)
            intents=intents,
            help_command=None,
            activity=nextcord.Activity(
                type=nextcord.ActivityType.watching,
                name="NovaOps Operations | /help"
            )
        )
        
        # Initialize config and state
        self.config = Config()
        self._ready = asyncio.Event()
        self._reconnecting = False
        logger.info("🤖 NovaOps Discord Bot initialized")
    
    async def on_ready(self):
        """Called when bot is ready"""
        logger.info(f"✅ {self.user} is online and ready!")
        logger.info(f"📡 Connected to {len(self.guilds)} servers")
        logger.info(f"🎯 Guild IDs: {[guild.id for guild in self.guilds]}")
        
        # Load cogs
        await self.load_cogs()
        
        # Sync slash commands
        if self.config.GUILD_IDS:
            for guild_id in self.config.GUILD_IDS:
                guild = self.get_guild(guild_id)
                if guild:
                    logger.info(f"🔄 Syncing commands for {guild.name}")
                    await self.sync_application_commands(guild_id=guild_id)
        else:
            logger.info("🔄 Syncing global commands")
            await self.sync_application_commands()
        
        # Set ready flag
        self._ready.set()
        logger.info("✅ NovaOps Discord Command Center is fully operational!")
        self.print_startup_summary()
    
    async def on_disconnect(self):
        """Called when bot disconnects from Discord"""
        logger.warning("❌ Bot disconnected from Discord")
        self._ready.clear()
        self._reconnecting = True
    
    async def on_resumed(self):
        """Called when bot reconnects to Discord"""
        logger.info("✅ Bot reconnected to Discord")
        self._ready.set()
        self._reconnecting = False
    
    async def wait_until_ready(self) -> None:
        """Wait until the bot is fully ready"""
        await super().wait_until_ready()
        await self._ready.wait()
    
    async def load_cogs(self):
        """Load all cogs"""
        # Define cog files relative to discord_bot/cogs directory
        cog_files = [
            "discord_bot.cogs.tasks",
            "discord_bot.cogs.ai_chat", 
            "discord_bot.cogs.meetings",
            "discord_bot.cogs.diagnostics",
            "discord_bot.cogs.team",
            "discord_bot.cogs.help_commands"
        ]
        
        loaded_cogs = []
        failed_cogs = []
        
        for cog in cog_files:
            try:
                await self.load_extension(cog)
                loaded_cogs.append(cog.split('.')[-1])
                logger.info(f"✅ Loaded cog: {cog}")
            except Exception as e:
                failed_cogs.append(cog.split('.')[-1])
                logger.error(f"❌ Failed to load cog {cog}: {str(e)}")
                logger.exception(e)  # Log full traceback
        
        logger.info(f"📦 Loaded {len(loaded_cogs)} cogs: {', '.join(loaded_cogs)}")
        if failed_cogs:
            logger.warning(f"⚠️ Failed cogs: {', '.join(failed_cogs)}")
    
    def print_startup_summary(self):
        """Print startup summary"""
        commands_list = []
        for command in self.get_all_application_commands():
            commands_list.append(f"/{command.name}")
        
        print("\n" + "="*60)
        print("🚀 NOVAOPS DISCORD COMMAND CENTER")
        print("="*60)
        print(f"✅ Bot Status: ONLINE")
        print(f"✅ Bot User: {self.user}")
        print(f"✅ Bot ID: {self.user.id}")
        print(f"✅ Servers: {len(self.guilds)}")
        print(f"✅ Slash Commands: {len(commands_list)}")
        print(f"✅ Commands Available: {', '.join(commands_list[:10])}")
        if len(commands_list) > 10:
            print(f"   ... and {len(commands_list) - 10} more")
        print(f"✅ Voice Transcription: Ready")
        print(f"✅ AI Integration: Connected")
        print("="*60)
        print("💡 Try /help in Discord to see all commands")
        print("🎤 Use /start-recording to capture meetings")
        print("🧠 Use /ask to chat with NovaOps AI")
        print("="*60 + "\n")

    async def on_application_command_error(self, interaction: nextcord.Interaction, error: Exception):
        """Handle application command errors"""
        error_msg = str(error)
        error_type = type(error).__name__
        
        # Log full error with context
        logger.error(f"Command error in {interaction.application_command.name}")
        logger.error(f"Error type: {error_type}")
        logger.error(f"Error message: {error_msg}")
        logger.exception(error)  # Log full traceback
        
        # Send user-friendly error message
        if not interaction.response.is_done():
            await interaction.response.send_message(
                f"❌ An error occurred: {error_msg}\nType: {error_type}",
                ephemeral=True
            )

def validate_token(token: str) -> bool:
    """Validate Discord bot token format"""
    if not token:
        logger.error("❌ No Discord token provided")
        return False
        
    parts = token.split('.')
    if len(parts) != 3:
        logger.error("❌ Invalid Discord token format - should have 3 parts separated by dots")
        return False
        
    try:
        # Check if middle part decodes as valid base64
        import base64
        base64.b64decode(f"{parts[1]}==")
        return True
    except Exception:
        logger.error("❌ Invalid Discord token format - failed base64 validation")
        return False

async def main():
    """Main entry point"""
    logger.info("🚀 Starting NovaOps Discord Command Center...")
    
    try:
        # Load environment variables
        try:
            from dotenv import load_dotenv
            load_dotenv()
            logger.info("✅ Loaded environment variables from .env")
        except ImportError:
            logger.warning("⚠️ python-dotenv not installed, using system environment")
    
        # Create bot instance
        bot = NovaOpsBot()
        
        # Validate token
        if not bot.config.DISCORD_TOKEN:
            logger.error("❌ No Discord token found! Check your .env file or config.py")
            return
            
        if not validate_token(bot.config.DISCORD_TOKEN):
            logger.error("❌ Invalid Discord token format")
            return
        
        # Run the bot
        logger.info("🔄 Connecting to Discord...")
        await bot.start(bot.config.DISCORD_TOKEN)
        
    except Exception as e:
        logger.error(f"❌ Failed to start bot: {e}")
        logger.exception(e)  # Log full traceback
        logger.error("Please verify:")
        logger.error("1. Token is from a Bot (not application)")
        logger.error("2. Bot is added to a server")
        logger.error("3. All intents are enabled")
        sys.exit(1)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("👋 Shutting down NovaOps Discord Command Center...") 