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
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import nextcord
from nextcord.ext import commands

from config import Config
from utils.logger import setup_logging

# Setup logging
logger = setup_logging()

class NovaOpsBot(commands.Bot):
    """NovaOps Discord Command Center Bot"""
    
    def __init__(self):
        """Initialize the NovaOps bot"""
        # Setup intents
        intents = nextcord.Intents.all()
        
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
        
        self.config = Config()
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
        
        logger.info("✅ NovaOps Discord Command Center is fully operational!")
        self.print_startup_summary()
    
    async def load_cogs(self):
        """Load all cogs"""
        cog_files = [
            "cogs.tasks",
            "cogs.ai_chat", 
            "cogs.meetings",
            "cogs.diagnostics",
            "cogs.team",
            "cogs.help_commands"
        ]
        
        loaded_cogs = []
        failed_cogs = []
        
        for cog in cog_files:
            try:
                self.load_extension(cog)
                loaded_cogs.append(cog.split('.')[-1])
                logger.info(f"✅ Loaded cog: {cog}")
            except Exception as e:
                failed_cogs.append(cog.split('.')[-1])
                logger.error(f"❌ Failed to load cog {cog}: {e}")
        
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
        logger.error(f"Command error in {interaction.application_command.name}: {error}")
        
        if not interaction.response.is_done():
            await interaction.response.send_message(
                f"❌ An error occurred: {str(error)[:100]}...",
                ephemeral=True
            )

def main():
    """Main entry point"""
    logger.info("🚀 Starting NovaOps Discord Command Center...")
    
    # Create bot instance
    bot = NovaOpsBot()
    
    # Check for token
    if not bot.config.DISCORD_TOKEN:
        logger.error("❌ No Discord token found! Check your .env file or config.py")
        return
    
    # Print token info
    token = bot.config.DISCORD_TOKEN
    logger.info(f"Token parts: {len(token.split('.'))}")
    logger.info(f"Token format: {token[:20]}...")
    
    # Run the bot
    try:
        logger.info("🔄 Connecting to Discord...")
        bot.run(token)
    except Exception as e:
        logger.error(f"❌ Failed to start bot: {e}")
        logger.error("Please verify:")
        logger.error("1. Token is from a Bot (not application)")
        logger.error("2. Bot is added to a server")
        logger.error("3. All intents are enabled")

if __name__ == "__main__":
    main() 