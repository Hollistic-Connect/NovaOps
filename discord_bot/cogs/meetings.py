"""
NovaOps Meetings Cog
Handles voice recording, transcription, and meeting management
"""

import logging
import asyncio
from typing import Optional
from datetime import datetime
import json
from pathlib import Path

import nextcord
from nextcord.ext import commands

from utils.transcriber import get_transcriber
from utils.logger import log_command_usage, log_error

logger = logging.getLogger('novaops.discord.cogs.meetings')

class MeetingsCog(commands.Cog):
    """Meeting Recording and Transcription Commands"""
    
    def __init__(self, bot):
        """Initialize the Meetings cog"""
        self.bot = bot
        self.transcriber = None
        self.active_sessions = {}
        self._ready = asyncio.Event()
        self._init_lock = asyncio.Lock()
        self._init_task = None
        logger.info("✅ Meetings cog initialized")
    
    async def ensure_initialized(self):
        """Ensure transcriber is initialized"""
        if self._ready.is_set():
            return
        
        async with self._init_lock:
            if self._init_task is None:
                self._init_task = asyncio.create_task(self._init_transcriber())
            
            try:
                await asyncio.wait_for(self._init_task, timeout=30.0)
                await self._ready.wait()
            except asyncio.TimeoutError:
                logger.error("❌ Timeout waiting for transcriber to initialize")
                raise RuntimeError("Failed to initialize transcriber")
            except Exception as e:
                logger.error(f"❌ Error initializing transcriber: {e}")
                logger.exception(e)
                raise
    
    async def _init_transcriber(self):
        """Initialize transcriber"""
        try:
            self.transcriber = get_transcriber()
            if not self.transcriber:
                raise RuntimeError("Failed to get transcriber instance")
            self._ready.set()
            logger.info("✅ Transcriber initialized successfully")
        except Exception as e:
            logger.error(f"❌ Failed to initialize transcriber: {e}")
            logger.exception(e)
            self._ready.clear()
            raise
    
    async def cog_before_invoke(self, ctx: commands.Context):
        """Ensure initialization before any command"""
        await self.ensure_initialized()
    
    @nextcord.slash_command(
        name="start-recording",
        description="Start recording a voice channel for transcription"
    )
    async def start_recording_command(
        self,
        interaction: nextcord.Interaction,
        channel: nextcord.VoiceChannel = nextcord.SlashOption(
            description="Voice channel to record (optional - uses your current channel)",
            required=False,
            default=None
        )
    ):
        """Start recording a voice channel"""
        try:
            # Ensure initialization
            await self.ensure_initialized()
            
            log_command_usage(
                str(interaction.user.id),
                interaction.user.display_name,
                "start-recording",
                str(interaction.guild_id) if interaction.guild else None
            )
            
            # Determine which channel to record
            target_channel = channel
            if not target_channel:
                # Try to get user's current voice channel
                if interaction.user.voice and interaction.user.voice.channel:
                    target_channel = interaction.user.voice.channel
                else:
                    await interaction.response.send_message(
                        "❌ You must be in a voice channel or specify one to record!",
                        ephemeral=True
                    )
                    return
            
            # Check if we already have a recording session for this channel
            session_key = f"{interaction.guild_id}_{target_channel.id}"
            if session_key in self.active_sessions:
                await interaction.response.send_message(
                    f"❌ Already recording {target_channel.name}! Use `/stop-recording` first.",
                    ephemeral=True
                )
                return
            
            await interaction.response.defer()
            
            # Start the recording
            result = await self.transcriber.start_recording(
                guild_id=interaction.guild_id,
                channel_id=target_channel.id
            )
            
            if result["success"]:
                # Store session info
                self.active_sessions[session_key] = {
                    "session_id": result["session_id"],
                    "channel": target_channel,
                    "started_by": interaction.user,
                    "guild_id": interaction.guild_id,
                    "start_time": datetime.now()
                }
                
                # Create success embed
                embed = nextcord.Embed(
                    title="🎤 Recording Started",
                    description=f"Now recording voice channel: **{target_channel.name}**",
                    color=0xff0000
                )
                embed.add_field(
                    name="Session ID",
                    value=result["session_id"][:16] + "...",
                    inline=True
                )
                embed.add_field(
                    name="Started By",
                    value=interaction.user.display_name,
                    inline=True
                )
                embed.add_field(
                    name="Channel",
                    value=target_channel.name,
                    inline=True
                )
                embed.add_field(
                    name="📝 Instructions",
                    value="• Speak clearly for best transcription\n• Use `/stop-recording` when done\n• Recording will auto-analyze for tasks and insights",
                    inline=False
                )
                embed.set_footer(text="🎙️ Recording in progress... Speak clearly!")
                
                await interaction.followup.send(embed=embed)
                
                # Try to join the voice channel
                try:
                    voice_client = await target_channel.connect()
                    logger.info(f"🎤 Joined voice channel: {target_channel.name}")
                except Exception as e:
                    logger.warning(f"Could not join voice channel: {e}")
                    logger.exception(e)
                    # Recording can still work without joining
                
            else:
                error_embed = nextcord.Embed(
                    title="❌ Recording Failed",
                    description=result["message"],
                    color=0xff0000
                )
                await interaction.followup.send(embed=error_embed, ephemeral=True)
                
        except Exception as e:
            error_msg = f"Error starting recording: {str(e)}"
            log_error("meetings", e, {
                "user": str(interaction.user.id),
                "channel": str(channel) if channel else None,
                "error": error_msg
            })
            logger.exception(e)
            
            try:
                await interaction.followup.send(
                    f"❌ {error_msg}",
                    ephemeral=True
                )
            except:
                await interaction.response.send_message(
                    f"❌ {error_msg}",
                    ephemeral=True
                )
    
    @nextcord.slash_command(
        name="stop-recording",
        description="Stop recording and generate transcript"
    )
    async def stop_recording_command(
        self,
        interaction: nextcord.Interaction,
        channel: nextcord.VoiceChannel = nextcord.SlashOption(
            description="Voice channel to stop recording (optional - auto-detects)",
            required=False,
            default=None
        )
    ):
        """Stop recording and process transcript"""
        try:
            # Ensure initialization
            await self.ensure_initialized()
            
            log_command_usage(
                str(interaction.user.id),
                interaction.user.display_name,
                "stop-recording",
                str(interaction.guild_id) if interaction.guild else None
            )
            
            await interaction.response.defer()
            
            # Find the recording session
            target_session = None
            session_key = None
            
            if channel:
                session_key = f"{interaction.guild_id}_{channel.id}"
                target_session = self.active_sessions.get(session_key)
            else:
                # Find any active session in this guild
                for key, session in self.active_sessions.items():
                    if session["guild_id"] == interaction.guild_id:
                        target_session = session
                        session_key = key
                        break
            
            if not target_session:
                await interaction.followup.send(
                    "❌ No active recording found! Use `/start-recording` first.",
                    ephemeral=True
                )
                return
            
            # Stop the recording
            result = await self.transcriber.stop_recording(target_session["session_id"])
            
            if result["success"]:
                # Calculate duration
                duration = (datetime.now() - target_session["start_time"]).total_seconds() / 60
                
                # Clean up
                if session_key in self.active_sessions:
                    del self.active_sessions[session_key]
                
                # Disconnect from voice if connected
                try:
                    voice_client = nextcord.utils.get(self.bot.voice_clients, guild__id=interaction.guild_id)
                    if voice_client:
                        await voice_client.disconnect()
                        logger.info("🎤 Disconnected from voice channel")
                except Exception as e:
                    logger.warning(f"Error disconnecting from voice: {e}")
                    logger.exception(e)
                
                # Create results embed
                meeting_data = result["meeting_data"]
                embed = nextcord.Embed(
                    title="🎤 Recording Complete",
                    description="Meeting has been recorded and analyzed!",
                    color=0x00ff00
                )
                
                # Basic info
                embed.add_field(
                    name="📊 Recording Stats",
                    value=f"Duration: {duration:.1f} minutes\nChannel: {target_session['channel'].name}",
                    inline=True
                )
                
                # Analysis summary
                analysis = meeting_data.get("analysis", {})
                word_count = analysis.get("word_count", 0)
                task_count = len(analysis.get("tasks", []))
                decision_count = len(analysis.get("decisions", []))
                
                embed.add_field(
                    name="📝 Analysis",
                    value=f"Words: {word_count}\nTasks: {task_count}\nDecisions: {decision_count}",
                    inline=True
                )
                
                embed.add_field(
                    name="💾 Saved",
                    value=f"Meeting ID: `{meeting_data['session_id'][:16]}...`",
                    inline=True
                )
                
                # Show some extracted content
                if analysis.get("tasks"):
                    task_preview = "\n".join([f"• {task}" for task in analysis["tasks"][:3]])
                    if len(analysis["tasks"]) > 3:
                        task_preview += f"\n... and {len(analysis['tasks']) - 3} more"
                    embed.add_field(
                        name="✅ Action Items Found",
                        value=task_preview,
                        inline=False
                    )
                
                if analysis.get("decisions"):
                    decision_preview = "\n".join([f"• {decision}" for decision in analysis["decisions"][:2]])
                    if len(analysis["decisions"]) > 2:
                        decision_preview += f"\n... and {len(analysis['decisions']) - 2} more"
                    embed.add_field(
                        name="🎯 Decisions Made",
                        value=decision_preview,
                        inline=False
                    )
                
                embed.add_field(
                    name="📋 Next Steps",
                    value="• Use `/summarize-meeting` to see full analysis\n• Tasks can be created with `/create-task`\n• All data saved to meeting logs",
                    inline=False
                )
                
                embed.set_footer(text=f"Recording stopped by {interaction.user.display_name}")
                
                await interaction.followup.send(embed=embed)
                
            else:
                error_embed = nextcord.Embed(
                    title="❌ Stop Recording Failed",
                    description=result["message"],
                    color=0xff0000
                )
                await interaction.followup.send(embed=error_embed, ephemeral=True)
                
        except Exception as e:
            error_msg = f"Error stopping recording: {str(e)}"
            log_error("meetings", e, {
                "user": str(interaction.user.id),
                "error": error_msg
            })
            logger.exception(e)
            
            await interaction.followup.send(
                f"❌ {error_msg}",
                ephemeral=True
            )
    
    @nextcord.slash_command(
        name="recording-status",
        description="Check if there's an active recording"
    )
    async def recording_status_command(
        self,
        interaction: nextcord.Interaction
    ):
        """Check recording status"""
        try:
            # Ensure initialization
            await self.ensure_initialized()
            
            log_command_usage(
                str(interaction.user.id),
                interaction.user.display_name,
                "recording-status",
                str(interaction.guild_id) if interaction.guild else None
            )
            
            # Find active sessions for this guild
            guild_sessions = []
            for session in self.active_sessions.values():
                if session["guild_id"] == interaction.guild_id:
                    guild_sessions.append(session)
            
            if not guild_sessions:
                embed = nextcord.Embed(
                    title="🎤 Recording Status",
                    description="No active recordings in this server.",
                    color=0x999999
                )
                embed.add_field(
                    name="💡 Get Started",
                    value="Use `/start-recording` to begin capturing meetings!",
                    inline=False
                )
            else:
                embed = nextcord.Embed(
                    title="🎤 Recording Status",
                    description=f"Found {len(guild_sessions)} active recording(s)",
                    color=0xff0000
                )
                
                for i, session in enumerate(guild_sessions, 1):
                    duration = (datetime.now() - session["start_time"]).total_seconds() / 60
                    
                    embed.add_field(
                        name=f"Recording {i}",
                        value=f"🎙️ Channel: {session['channel'].name}\n👤 Started by: {session['started_by'].display_name}\n⏱️ Duration: {duration:.1f} minutes\n🆔 Session: `{session['session_id'][:16]}...`",
                        inline=True
                    )
                
                embed.add_field(
                    name="⏹️ Stop Recording",
                    value="Use `/stop-recording` to end and analyze",
                    inline=False
                )
            
            await interaction.response.send_message(embed=embed, ephemeral=True)
            
        except Exception as e:
            error_msg = f"Error checking status: {str(e)}"
            log_error("meetings", e, {
                "user": str(interaction.user.id),
                "error": error_msg
            })
            logger.exception(e)
            
            await interaction.response.send_message(
                f"❌ {error_msg}",
                ephemeral=True
            )
    
    @nextcord.slash_command(
        name="log",
        description="Log an insight or note to the knowledge base"
    )
    async def log_command(
        self,
        interaction: nextcord.Interaction,
        note: str = nextcord.SlashOption(
            description="The insight or note to log",
            required=True
        ),
        category: str = nextcord.SlashOption(
            description="Category for the note",
            required=False,
            default="general",
            choices=["general", "idea", "task", "decision", "insight", "meeting", "reminder"]
        )
    ):
        """Log an insight or note"""
        try:
            # Ensure initialization
            await self.ensure_initialized()
            
            log_command_usage(
                str(interaction.user.id),
                interaction.user.display_name,
                f"log: {note[:30]}...",
                str(interaction.guild_id) if interaction.guild else None
            )
            
            await interaction.response.defer()
            
            # Save the insight using AI connector
            from utils.ai_connector import get_ai_connector
            ai_connector = get_ai_connector()
            
            result = await ai_connector.log_insight(note, str(interaction.user.id))
            
            if result["success"]:
                embed = nextcord.Embed(
                    title="📝 Note Logged",
                    description=note,
                    color=0x00ff00
                )
                embed.add_field(
                    name="Category",
                    value=category.title(),
                    inline=True
                )
                embed.add_field(
                    name="Logged By",
                    value=interaction.user.display_name,
                    inline=True
                )
                embed.set_footer(text="✅ Note saved to knowledge base")
                
                await interaction.followup.send(embed=embed)
                
                # Also log to local file
                await self._log_note_locally(note, category, interaction.user.display_name)
                
            else:
                error_embed = nextcord.Embed(
                    title="❌ Logging Failed",
                    description=result["message"],
                    color=0xff0000
                )
                await interaction.followup.send(embed=error_embed, ephemeral=True)
                
        except Exception as e:
            error_msg = f"Error logging note: {str(e)}"
            log_error("meetings", e, {
                "user": str(interaction.user.id),
                "note": note[:100],
                "error": error_msg
            })
            logger.exception(e)
            
            await interaction.followup.send(
                f"❌ {error_msg}",
                ephemeral=True
            )
    
    async def _log_note_locally(self, note: str, category: str, user: str):
        """Log note to local file"""
        try:
            logs_dir = Path("logs")
            logs_dir.mkdir(exist_ok=True)
            
            # Create log entry
            log_entry = {
                "timestamp": datetime.now().isoformat(),
                "type": "note",
                "category": category,
                "content": note,
                "user": user,
                "source": "discord"
            }
            
            # Save to insights file
            insights_file = logs_dir / "insights.jsonl"
            async with aiofiles.open(insights_file, 'a', encoding='utf-8') as f:
                await f.write(json.dumps(log_entry) + '\n')
            
            logger.info(f"📝 Logged note locally: {note[:50]}...")
            
        except Exception as e:
            logger.error(f"Error logging note locally: {e}")
            logger.exception(e)

def setup(bot):
    """Add the cog to the bot"""
    bot.add_cog(MeetingsCog(bot)) 