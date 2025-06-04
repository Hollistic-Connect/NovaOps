"""
Fix NovaOps Bot Slash Commands
This script ensures all slash commands are properly registered
"""

import os
import sys
import json
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("fix_commands")

# Add paths
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'novaops-discord'))

# Load settings
settings_path = os.path.join("novaops-discord", "utils", "settings.json")
with open(settings_path, 'r') as f:
    settings = json.load(f)
    DISCORD_TOKEN = settings["discord"]["token"]

import nextcord
from nextcord.ext import commands

# Create bot with all intents
intents = nextcord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

# Import the NovaOps integration
from novaops_integration import NovaOpsDiscord

# Store the NovaOps instance
novaops_instance = None

@bot.event
async def on_ready():
    global novaops_instance
    
    logger.info(f"Bot connected as {bot.user.name} ({bot.user.id})")
    logger.info(f"Connected to {len(bot.guilds)} guilds")
    
    # Initialize NovaOps
    novaops_instance = NovaOpsDiscord(bot)
    logger.info("NovaOps integration initialized")
    
    # Add all slash commands manually
    from slash_commands import NovaOpsCommands
    
    # Remove old cog if exists
    try:
        bot.remove_cog("NovaOpsCommands")
    except:
        pass
    
    # Add the cog
    bot.add_cog(NovaOpsCommands(bot))
    logger.info("NovaOpsCommands cog added")
    
    # Sync to each guild
    for guild in bot.guilds:
        try:
            logger.info(f"Syncing commands to {guild.name} ({guild.id})...")
            synced = await bot.sync_application_commands(guild_id=guild.id)
            logger.info(f"✅ Synced {len(synced)} commands to {guild.name}")
            
            # List all commands
            for cmd in synced:
                logger.info(f"  - /{cmd.name}: {cmd.description}")
                
        except Exception as e:
            logger.error(f"Failed to sync to {guild.name}: {e}")
            import traceback
            traceback.print_exc()
    
    logger.info("\nAll commands synced! The bot is ready to use.")
    logger.info("Available commands:")
    logger.info("  /help - Show all commands")
    logger.info("  /status - Check system status")
    logger.info("  /add-task - Add a new task")
    logger.info("  /view-tasks - View tasks")
    logger.info("  /ask-anonova - Ask the AI")
    logger.info("  And many more...")
    
    # Set status
    await bot.change_presence(
        activity=nextcord.Activity(
            type=nextcord.ActivityType.listening,
            name="NovaOps commands | /help"
        )
    )

# Add the help command directly
@bot.slash_command(name="help", description="Show available NovaOps commands")
async def help_command(interaction: nextcord.Interaction):
    """Show help information"""
    embed = nextcord.Embed(
        title="🤖 NovaOps Command Center",
        description="Your AI-powered assistant for MystiConnect",
        color=0x38bdf8
    )
    
    embed.add_field(
        name="📋 Task Management",
        value=(
            "`/add-task` - Add a new task\n"
            "`/view-tasks` - View tasks\n"
            "`/complete-task` - Mark task done\n"
            "`/task-summary` - Task overview"
        ),
        inline=False
    )
    
    embed.add_field(
        name="⚙️ System",
        value=(
            "`/status` - System status\n"
            "`/agent-report` - Agent reports\n"
            "`/bug-report` - Report a bug"
        ),
        inline=False
    )
    
    embed.add_field(
        name="🧠 AI Features",
        value=(
            "`/ask-anonova` - Ask AI anything\n"
            "`/ai-check` - AI system status"
        ),
        inline=False
    )
    
    embed.add_field(
        name="📈 Campaigns",
        value=(
            "`/campaign-status` - Check campaigns\n"
            "`/submit-scroll` - Submit content\n"
            "`/brand-check` - Check branding"
        ),
        inline=False
    )
    
    await interaction.response.send_message(embed=embed)

# Quick test command
@bot.slash_command(name="test-novaops", description="Test NovaOps integration")
async def test_novaops(interaction: nextcord.Interaction):
    """Test the NovaOps integration"""
    if novaops_instance:
        success, message = await novaops_instance.process_command(
            "/status",
            str(interaction.user.id),
            interaction.user.name,
            {}
        )
        await interaction.response.send_message(message)
    else:
        await interaction.response.send_message("❌ NovaOps not initialized yet")

# Error handler
@bot.event
async def on_application_command_error(interaction: nextcord.Interaction, error):
    logger.error(f"Command error: {error}")
    if interaction.response.is_done():
        await interaction.followup.send(f"❌ An error occurred: {str(error)}", ephemeral=True)
    else:
        await interaction.response.send_message(f"❌ An error occurred: {str(error)}", ephemeral=True)

if __name__ == "__main__":
    logger.info("Starting NovaOps Discord Bot with fixed commands...")
    logger.info(f"Token: {DISCORD_TOKEN[:20]}...{DISCORD_TOKEN[-10:]}")
    
    try:
        bot.run(DISCORD_TOKEN)
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Failed to start bot: {e}")
        import traceback
        traceback.print_exc() 