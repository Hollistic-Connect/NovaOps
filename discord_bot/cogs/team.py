"""
NovaOps Team Cog
Handles team communication, notifications, and collaboration
"""

import logging
from typing import Optional, List

import nextcord
from nextcord.ext import commands

from utils.logger import log_command_usage, log_error

logger = logging.getLogger('novaops.discord.cogs.team')

class TeamCog(commands.Cog):
    """Team Communication and Management Commands"""
    
    def __init__(self, bot):
        """Initialize the Team cog"""
        self.bot = bot
        logger.info("✅ Team cog initialized")
    
    @nextcord.slash_command(
        name="notify",
        description="Send a notification to team members"
    )
    async def notify_command(
        self,
        interaction: nextcord.Interaction,
        message: str = nextcord.SlashOption(
            description="Message to send",
            required=True
        ),
        priority: str = nextcord.SlashOption(
            description="Notification priority",
            required=False,
            default="normal",
            choices=["low", "normal", "high", "urgent"]
        ),
        channel: nextcord.TextChannel = nextcord.SlashOption(
            description="Channel to send to (optional - uses current channel)",
            required=False,
            default=None
        )
    ):
        """Send a team notification"""
        try:
            log_command_usage(
                str(interaction.user.id),
                interaction.user.display_name,
                f"notify: {message[:30]}...",
                str(interaction.guild_id) if interaction.guild else None
            )
            
            target_channel = channel or interaction.channel
            
            # Create notification embed
            color_map = {
                "low": 0x999999,
                "normal": 0x0099ff,
                "high": 0xffaa00,
                "urgent": 0xff0000
            }
            
            priority_emoji = {
                "low": "🔵",
                "normal": "⚪",
                "high": "🟡",
                "urgent": "🔴"
            }
            
            embed = nextcord.Embed(
                title=f"{priority_emoji.get(priority, '⚪')} Team Notification",
                description=message,
                color=color_map.get(priority, 0x0099ff)
            )
            
            embed.add_field(
                name="Priority",
                value=priority.title(),
                inline=True
            )
            embed.add_field(
                name="From",
                value=interaction.user.display_name,
                inline=True
            )
            embed.add_field(
                name="Channel",
                value=target_channel.mention,
                inline=True
            )
            
            from datetime import datetime
            embed.set_footer(text=f"Sent at {datetime.now().strftime('%H:%M:%S')}")
            
            # Send notification
            if priority == "urgent":
                # For urgent notifications, also ping @here
                content = "@here **URGENT NOTIFICATION**"
            else:
                content = None
            
            await target_channel.send(content=content, embed=embed)
            
            # Confirm to sender
            await interaction.response.send_message(
                f"✅ Notification sent to {target_channel.mention}",
                ephemeral=True
            )
            
        except Exception as e:
            log_error("team", e, {"user": str(interaction.user.id), "message": message[:100]})
            await interaction.response.send_message(
                f"❌ Error sending notification: {str(e)[:100]}...",
                ephemeral=True
            )
    
    @nextcord.slash_command(
        name="standup",
        description="Create a daily standup template"
    )
    async def standup_command(
        self,
        interaction: nextcord.Interaction,
        date: str = nextcord.SlashOption(
            description="Date for standup (optional - uses today)",
            required=False,
            default=""
        )
    ):
        """Create a daily standup template"""
        try:
            log_command_usage(
                str(interaction.user.id),
                interaction.user.display_name,
                f"standup: {date}",
                str(interaction.guild_id) if interaction.guild else None
            )
            
            from datetime import datetime
            
            if not date:
                date = datetime.now().strftime("%Y-%m-%d")
            
            embed = nextcord.Embed(
                title=f"📋 Daily Standup - {date}",
                description="Please share your updates below:",
                color=0x00ff00
            )
            
            embed.add_field(
                name="✅ What did you accomplish yesterday?",
                value="Click the reactions below to add your updates",
                inline=False
            )
            embed.add_field(
                name="🎯 What are you working on today?",
                value="Use the thread below to discuss",
                inline=False
            )
            embed.add_field(
                name="🚧 Any blockers or need help?",
                value="Tag team members if you need assistance",
                inline=False
            )
            
            embed.set_footer(text=f"Started by {interaction.user.display_name}")
            
            await interaction.response.send_message(embed=embed)
            
            # Get the message to add reactions
            message = await interaction.original_response()
            await message.add_reaction("✅")  # Completed
            await message.add_reaction("🎯")  # Working on
            await message.add_reaction("🚧")  # Blockers
            
            # Create a thread for discussion
            try:
                thread = await message.create_thread(
                    name=f"Standup Discussion - {date}",
                    auto_archive_duration=1440  # 24 hours
                )
                await thread.send("💬 Use this thread to discuss standup items in detail!")
            except Exception as e:
                logger.warning(f"Could not create thread: {e}")
            
        except Exception as e:
            log_error("team", e, {"user": str(interaction.user.id), "date": date})
            await interaction.response.send_message(
                f"❌ Error creating standup: {str(e)[:100]}...",
                ephemeral=True
            )
    
    @nextcord.slash_command(
        name="schedule",
        description="Schedule a team meeting or event"
    )
    async def schedule_command(
        self,
        interaction: nextcord.Interaction,
        title: str = nextcord.SlashOption(
            description="Meeting/event title",
            required=True
        ),
        datetime_str: str = nextcord.SlashOption(
            description="Date and time (e.g., '2025-01-15 14:00')",
            required=True
        ),
        description: str = nextcord.SlashOption(
            description="Meeting description",
            required=False,
            default=""
        ),
        duration: int = nextcord.SlashOption(
            description="Duration in minutes",
            required=False,
            default=60
        )
    ):
        """Schedule a team meeting or event"""
        try:
            log_command_usage(
                str(interaction.user.id),
                interaction.user.display_name,
                f"schedule: {title}",
                str(interaction.guild_id) if interaction.guild else None
            )
            
            embed = nextcord.Embed(
                title="📅 Team Meeting Scheduled",
                color=0x0099ff
            )
            
            embed.add_field(
                name="📝 Title",
                value=title,
                inline=False
            )
            embed.add_field(
                name="🕐 Date & Time",
                value=datetime_str,
                inline=True
            )
            embed.add_field(
                name="⏱️ Duration",
                value=f"{duration} minutes",
                inline=True
            )
            embed.add_field(
                name="👤 Organizer",
                value=interaction.user.display_name,
                inline=True
            )
            
            if description:
                embed.add_field(
                    name="📋 Description",
                    value=description,
                    inline=False
                )
            
            embed.add_field(
                name="📋 Actions",
                value="React with ✅ to confirm attendance\nReact with ❌ if you can't attend\nReact with ❓ if you're unsure",
                inline=False
            )
            
            embed.set_footer(text="💡 Use /start-recording during the meeting to capture notes")
            
            await interaction.response.send_message(embed=embed)
            
            # Add reaction options
            message = await interaction.original_response()
            await message.add_reaction("✅")  # Attending
            await message.add_reaction("❌")  # Not attending
            await message.add_reaction("❓")  # Maybe
            
            # Log the meeting
            await self._log_meeting_scheduled(title, datetime_str, description, duration, interaction.user.display_name)
            
        except Exception as e:
            log_error("team", e, {"user": str(interaction.user.id), "title": title})
            await interaction.response.send_message(
                f"❌ Error scheduling meeting: {str(e)[:100]}...",
                ephemeral=True
            )
    
    @nextcord.slash_command(
        name="team-status",
        description="Check team member availability and status"
    )
    async def team_status_command(
        self,
        interaction: nextcord.Interaction
    ):
        """Check team member status"""
        try:
            log_command_usage(
                str(interaction.user.id),
                interaction.user.display_name,
                "team-status",
                str(interaction.guild_id) if interaction.guild else None
            )
            
            embed = nextcord.Embed(
                title="👥 Team Status",
                description="Current team member availability",
                color=0x0099ff
            )
            
            # Get guild members
            guild = interaction.guild
            if not guild:
                await interaction.response.send_message(
                    "❌ This command can only be used in a server!",
                    ephemeral=True
                )
                return
            
            # Count members by status
            online_count = 0
            idle_count = 0
            dnd_count = 0
            offline_count = 0
            
            status_lists = {
                "🟢 Online": [],
                "🟡 Idle": [],
                "🔴 Do Not Disturb": [],
                "⚫ Offline": []
            }
            
            for member in guild.members:
                if member.bot:
                    continue
                
                status = str(member.status)
                
                if status == "online":
                    online_count += 1
                    status_lists["🟢 Online"].append(member.display_name)
                elif status == "idle":
                    idle_count += 1
                    status_lists["🟡 Idle"].append(member.display_name)
                elif status == "dnd":
                    dnd_count += 1
                    status_lists["🔴 Do Not Disturb"].append(member.display_name)
                else:
                    offline_count += 1
                    status_lists["⚫ Offline"].append(member.display_name)
            
            # Add summary
            total_members = online_count + idle_count + dnd_count + offline_count
            embed.add_field(
                name="📊 Summary",
                value=f"Total Members: {total_members}\n🟢 Online: {online_count}\n🟡 Idle: {idle_count}\n🔴 DND: {dnd_count}\n⚫ Offline: {offline_count}",
                inline=True
            )
            
            # Add status lists (limit to avoid message length issues)
            for status_name, members in status_lists.items():
                if members:
                    member_list = ", ".join(members[:10])  # Limit to 10 members
                    if len(members) > 10:
                        member_list += f"... and {len(members) - 10} more"
                    
                    embed.add_field(
                        name=status_name,
                        value=member_list or "None",
                        inline=True
                    )
            
            embed.set_footer(text="💡 Use /notify to send team notifications")
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            log_error("team", e, {"user": str(interaction.user.id)})
            await interaction.response.send_message(
                f"❌ Error getting team status: {str(e)[:100]}...",
                ephemeral=True
            )
    
    @nextcord.slash_command(
        name="reminder",
        description="Set a reminder for the team"
    )
    async def reminder_command(
        self,
        interaction: nextcord.Interaction,
        message: str = nextcord.SlashOption(
            description="Reminder message",
            required=True
        ),
        when: str = nextcord.SlashOption(
            description="When to remind (e.g., '10 minutes', '1 hour', '2025-01-15 14:00')",
            required=True
        )
    ):
        """Set a team reminder"""
        try:
            log_command_usage(
                str(interaction.user.id),
                interaction.user.display_name,
                f"reminder: {message[:30]}...",
                str(interaction.guild_id) if interaction.guild else None
            )
            
            # For now, just log the reminder
            # In a full implementation, you'd use a task scheduler
            embed = nextcord.Embed(
                title="⏰ Reminder Set",
                description=f"**Message:** {message}\n**When:** {when}",
                color=0xffaa00
            )
            
            embed.add_field(
                name="Set By",
                value=interaction.user.display_name,
                inline=True
            )
            embed.add_field(
                name="Channel",
                value=interaction.channel.mention,
                inline=True
            )
            
            embed.set_footer(text="⚠️ Note: Reminder system is simplified in this demo")
            
            await interaction.response.send_message(embed=embed)
            
            # Log the reminder
            await self._log_reminder(message, when, interaction.user.display_name, str(interaction.channel.id))
            
        except Exception as e:
            log_error("team", e, {"user": str(interaction.user.id), "message": message[:100]})
            await interaction.response.send_message(
                f"❌ Error setting reminder: {str(e)[:100]}...",
                ephemeral=True
            )
    
    async def _log_meeting_scheduled(self, title: str, datetime_str: str, description: str, duration: int, organizer: str):
        """Log scheduled meeting to file"""
        try:
            from pathlib import Path
            from datetime import datetime
            import json
            
            logs_dir = Path("logs")
            logs_dir.mkdir(exist_ok=True)
            
            # Create meeting entry
            meeting_entry = {
                "timestamp": datetime.now().isoformat(),
                "type": "meeting_scheduled",
                "title": title,
                "datetime": datetime_str,
                "description": description,
                "duration_minutes": duration,
                "organizer": organizer
            }
            
            # Save to meetings log
            meetings_file = logs_dir / "team_meetings.jsonl"
            with open(meetings_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(meeting_entry) + '\n')
            
            logger.info(f"📅 Logged meeting: {title}")
            
        except Exception as e:
            logger.error(f"Error logging meeting: {e}")
    
    async def _log_reminder(self, message: str, when: str, user: str, channel_id: str):
        """Log reminder to file"""
        try:
            from pathlib import Path
            from datetime import datetime
            import json
            
            logs_dir = Path("logs")
            logs_dir.mkdir(exist_ok=True)
            
            # Create reminder entry
            reminder_entry = {
                "timestamp": datetime.now().isoformat(),
                "type": "reminder_set",
                "message": message,
                "when": when,
                "user": user,
                "channel_id": channel_id
            }
            
            # Save to reminders log
            reminders_file = logs_dir / "team_reminders.jsonl"
            with open(reminders_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(reminder_entry) + '\n')
            
            logger.info(f"⏰ Logged reminder: {message[:50]}...")
            
        except Exception as e:
            logger.error(f"Error logging reminder: {e}")

def setup(bot):
    """Add the cog to the bot"""
    bot.add_cog(TeamCog(bot)) 