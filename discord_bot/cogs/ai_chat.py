"""
NovaOps AI Chat Cog
Handles AI conversation and question commands
"""

import logging
from typing import Optional

import nextcord
from nextcord.ext import commands

from utils.ai_connector import get_ai_connector
from utils.logger import log_command_usage, log_error

logger = logging.getLogger('novaops.discord.cogs.ai_chat')

class AIChatCog(commands.Cog):
    """AI Chat and Question Commands"""
    
    def __init__(self, bot):
        """Initialize the AI Chat cog"""
        self.bot = bot
        self.ai_connector = get_ai_connector()
        logger.info("✅ AI Chat cog initialized")
    
    @nextcord.slash_command(
        name="ask",
        description="Ask NovaOps AI a question"
    )
    async def ask_command(
        self,
        interaction: nextcord.Interaction,
        question: str = nextcord.SlashOption(
            description="Your question for NovaOps AI",
            required=True
        ),
        private: bool = nextcord.SlashOption(
            description="Make response private (only you can see it)",
            required=False,
            default=False
        )
    ):
        """Ask NovaOps AI a question"""
        try:
            # Log command usage
            log_command_usage(
                str(interaction.user.id),
                interaction.user.display_name,
                f"ask: {question[:50]}...",
                str(interaction.guild_id) if interaction.guild else None
            )
            
            # Show that we're processing
            await interaction.response.defer(ephemeral=private)
            
            # Prepare user context
            user_context = {
                "username": interaction.user.display_name,
                "user_id": str(interaction.user.id),
                "channel": interaction.channel.name if hasattr(interaction.channel, 'name') else "DM",
                "guild": interaction.guild.name if interaction.guild else "DM"
            }
            
            # Get AI response
            response = await self.ai_connector.ask_question(question, user_context)
            
            # Create embed for response
            embed = nextcord.Embed(
                title="🧠 NovaOps AI Response",
                description=response,
                color=0x00ff00
            )
            embed.add_field(
                name="Question",
                value=question[:1000] + ("..." if len(question) > 1000 else ""),
                inline=False
            )
            embed.set_footer(
                text=f"Asked by {interaction.user.display_name}",
                icon_url=interaction.user.avatar.url if interaction.user.avatar else None
            )
            
            # Send response
            await interaction.followup.send(embed=embed, ephemeral=private)
            
        except Exception as e:
            log_error("ai_chat", e, {"user": str(interaction.user.id), "question": question[:100]})
            
            error_embed = nextcord.Embed(
                title="❌ Error",
                description=f"Sorry, I encountered an error processing your question: {str(e)[:200]}...",
                color=0xff0000
            )
            
            try:
                await interaction.followup.send(embed=error_embed, ephemeral=True)
            except:
                await interaction.response.send_message(
                    f"❌ Error processing question: {str(e)[:100]}...",
                    ephemeral=True
                )
    
    @nextcord.slash_command(
        name="chat",
        description="Start an extended chat session with NovaOps AI"
    )
    async def chat_command(
        self,
        interaction: nextcord.Interaction,
        topic: str = nextcord.SlashOption(
            description="What would you like to chat about?",
            required=False,
            default="general"
        )
    ):
        """Start an extended chat session"""
        try:
            log_command_usage(
                str(interaction.user.id),
                interaction.user.display_name,
                f"chat: {topic}",
                str(interaction.guild_id) if interaction.guild else None
            )
            
            # Create chat session embed
            embed = nextcord.Embed(
                title="💬 NovaOps AI Chat Session",
                description=f"Starting chat session about: **{topic}**\n\nUse `/ask` to continue the conversation!",
                color=0x0099ff
            )
            embed.add_field(
                name="Available Commands",
                value="• `/ask [question]` - Ask a question\n• `/status` - Check system status\n• `/help` - See all commands",
                inline=False
            )
            embed.set_footer(text="💡 Tip: Use the 'private' option in /ask to keep responses private")
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            log_error("ai_chat", e, {"user": str(interaction.user.id), "topic": topic})
            await interaction.response.send_message(
                f"❌ Error starting chat: {str(e)[:100]}...",
                ephemeral=True
            )
    
    @nextcord.slash_command(
        name="summarize-meeting",
        description="Summarize the last recorded meeting"
    )
    async def summarize_meeting_command(
        self,
        interaction: nextcord.Interaction,
        meeting_id: str = nextcord.SlashOption(
            description="Meeting ID (optional - uses latest if not provided)",
            required=False,
            default=""
        )
    ):
        """Summarize a recorded meeting"""
        try:
            log_command_usage(
                str(interaction.user.id),
                interaction.user.display_name,
                f"summarize-meeting: {meeting_id}",
                str(interaction.guild_id) if interaction.guild else None
            )
            
            await interaction.response.defer()
            
            # Try to get meeting summary
            from pathlib import Path
            import json
            
            meeting_logs_dir = Path("logs/meeting_logs")
            
            if not meeting_logs_dir.exists():
                await interaction.followup.send(
                    "❌ No meeting logs found. Start a recording with `/start-recording` first!",
                    ephemeral=True
                )
                return
            
            # Find the meeting file
            meeting_files = list(meeting_logs_dir.glob("*.json"))
            
            if not meeting_files:
                await interaction.followup.send(
                    "❌ No recorded meetings found. Use `/start-recording` to capture meetings!",
                    ephemeral=True
                )
                return
            
            # Use latest meeting if no ID provided
            if not meeting_id:
                meeting_file = max(meeting_files, key=lambda f: f.stat().st_mtime)
            else:
                # Find meeting by ID
                meeting_file = None
                for file in meeting_files:
                    if meeting_id in file.name:
                        meeting_file = file
                        break
                
                if not meeting_file:
                    await interaction.followup.send(
                        f"❌ Meeting with ID '{meeting_id}' not found.",
                        ephemeral=True
                    )
                    return
            
            # Load meeting data
            with open(meeting_file, 'r', encoding='utf-8') as f:
                meeting_data = json.load(f)
            
            # Create summary embed
            embed = nextcord.Embed(
                title="📋 Meeting Summary",
                color=0x00ff00
            )
            
            # Basic info
            duration = meeting_data.get("duration_minutes", 0)
            embed.add_field(
                name="📅 Meeting Info",
                value=f"Duration: {duration:.1f} minutes\nDate: {meeting_data.get('start_time', 'Unknown')[:10]}",
                inline=True
            )
            
            # Analysis
            analysis = meeting_data.get("analysis", {})
            
            # Summary
            summary = analysis.get("summary", "No summary available")
            if len(summary) > 1000:
                summary = summary[:1000] + "..."
            embed.add_field(
                name="📝 Summary",
                value=summary,
                inline=False
            )
            
            # Tasks
            tasks = analysis.get("tasks", [])
            if tasks:
                task_text = "\n".join([f"• {task}" for task in tasks[:5]])
                if len(tasks) > 5:
                    task_text += f"\n... and {len(tasks) - 5} more"
                embed.add_field(
                    name="✅ Action Items",
                    value=task_text,
                    inline=False
                )
            
            # Decisions
            decisions = analysis.get("decisions", [])
            if decisions:
                decision_text = "\n".join([f"• {decision}" for decision in decisions[:3]])
                if len(decisions) > 3:
                    decision_text += f"\n... and {len(decisions) - 3} more"
                embed.add_field(
                    name="🎯 Decisions Made",
                    value=decision_text,
                    inline=False
                )
            
            embed.set_footer(text=f"Meeting ID: {meeting_data.get('session_id', 'unknown')[:16]}")
            
            await interaction.followup.send(embed=embed)
            
        except Exception as e:
            log_error("ai_chat", e, {"user": str(interaction.user.id), "meeting_id": meeting_id})
            await interaction.followup.send(
                f"❌ Error summarizing meeting: {str(e)[:100]}...",
                ephemeral=True
            )
    
    @nextcord.slash_command(
        name="brainstorm",
        description="Brainstorm ideas with NovaOps AI"
    )
    async def brainstorm_command(
        self,
        interaction: nextcord.Interaction,
        topic: str = nextcord.SlashOption(
            description="What would you like to brainstorm about?",
            required=True
        ),
        context: str = nextcord.SlashOption(
            description="Additional context or constraints",
            required=False,
            default=""
        )
    ):
        """Brainstorm ideas with AI"""
        try:
            log_command_usage(
                str(interaction.user.id),
                interaction.user.display_name,
                f"brainstorm: {topic[:30]}",
                str(interaction.guild_id) if interaction.guild else None
            )
            
            await interaction.response.defer()
            
            # Prepare brainstorming prompt
            prompt = f"Let's brainstorm ideas about: {topic}"
            if context:
                prompt += f"\nContext: {context}"
            prompt += "\nPlease provide creative, actionable ideas with brief explanations."
            
            # Get user context
            user_context = {
                "username": interaction.user.display_name,
                "user_id": str(interaction.user.id),
                "channel": interaction.channel.name if hasattr(interaction.channel, 'name') else "DM",
                "guild": interaction.guild.name if interaction.guild else "DM"
            }
            
            # Get AI response
            response = await self.ai_connector.ask_question(prompt, user_context)
            
            # Create embed
            embed = nextcord.Embed(
                title="🧠 Brainstorming Session",
                description=response,
                color=0xffaa00
            )
            embed.add_field(
                name="Topic",
                value=topic,
                inline=True
            )
            if context:
                embed.add_field(
                    name="Context", 
                    value=context[:500] + ("..." if len(context) > 500 else ""),
                    inline=True
                )
            embed.set_footer(
                text=f"Brainstormed with {interaction.user.display_name}",
                icon_url=interaction.user.avatar.url if interaction.user.avatar else None
            )
            
            await interaction.followup.send(embed=embed)
            
        except Exception as e:
            log_error("ai_chat", e, {"user": str(interaction.user.id), "topic": topic})
            await interaction.followup.send(
                f"❌ Error during brainstorming: {str(e)[:100]}...",
                ephemeral=True
            )

def setup(bot):
    """Add the cog to the bot"""
    bot.add_cog(AIChatCog(bot)) 