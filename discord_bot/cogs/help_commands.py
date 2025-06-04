"""
NovaOps Help Commands Cog
Provides help and command documentation
"""

import logging
from typing import Optional

import nextcord
from nextcord.ext import commands

from utils.logger import log_command_usage, log_error

logger = logging.getLogger('novaops.discord.cogs.help')

class HelpCommandsCog(commands.Cog):
    """Help and Documentation Commands"""
    
    def __init__(self, bot):
        """Initialize the Help Commands cog"""
        self.bot = bot
        logger.info("✅ Help Commands cog initialized")
    
    @nextcord.slash_command(
        name="help",
        description="Show available commands and how to use them"
    )
    async def help_command(
        self,
        interaction: nextcord.Interaction,
        category: str = nextcord.SlashOption(
            description="Command category to show help for",
            required=False,
            default="all",
            choices=["all", "ai", "tasks", "meetings", "team", "diagnostics"]
        )
    ):
        """Show help for commands"""
        try:
            log_command_usage(
                str(interaction.user.id),
                interaction.user.display_name,
                f"help: {category}",
                str(interaction.guild_id) if interaction.guild else None
            )
            
            if category == "all":
                await self._show_general_help(interaction)
            elif category == "ai":
                await self._show_ai_help(interaction)
            elif category == "tasks":
                await self._show_tasks_help(interaction)
            elif category == "meetings":
                await self._show_meetings_help(interaction)
            elif category == "team":
                await self._show_team_help(interaction)
            elif category == "diagnostics":
                await self._show_diagnostics_help(interaction)
            else:
                await self._show_general_help(interaction)
                
        except Exception as e:
            log_error("help", e, {"user": str(interaction.user.id), "category": category})
            await interaction.response.send_message(
                f"❌ Error showing help: {str(e)[:100]}...",
                ephemeral=True
            )
    
    async def _show_general_help(self, interaction):
        """Show general help overview"""
        embed = nextcord.Embed(
            title="🤖 NovaOps Discord Command Center",
            description="Your AI-powered operations command center. Choose a category below for detailed help.",
            color=0x0099ff
        )
        
        # Command categories
        embed.add_field(
            name="🧠 AI Commands",
            value="• `/ask` - Ask NovaOps AI questions\n• `/chat` - Start AI conversation\n• `/brainstorm` - Brainstorm ideas\n• `/summarize-meeting` - Meeting summaries",
            inline=True
        )
        
        embed.add_field(
            name="📋 Task Management",
            value="• `/create-task` - Create new tasks\n• `/assign` - Assign tasks\n• `/list-tasks` - View task list",
            inline=True
        )
        
        embed.add_field(
            name="🎤 Meeting Tools",
            value="• `/start-recording` - Record meetings\n• `/stop-recording` - Stop & analyze\n• `/log` - Log insights",
            inline=True
        )
        
        embed.add_field(
            name="👥 Team Collaboration",
            value="• `/notify` - Send team notifications\n• `/standup` - Daily standup template\n• `/schedule` - Schedule meetings\n• `/team-status` - Check availability",
            inline=True
        )
        
        embed.add_field(
            name="🔧 System Diagnostics",
            value="• `/status` - System status\n• `/health-check` - Health diagnostics\n• `/performance` - Performance metrics\n• `/logs` - View system logs",
            inline=True
        )
        
        embed.add_field(
            name="❓ Getting Help",
            value="Use `/help [category]` for detailed help on specific command groups.",
            inline=True
        )
        
        embed.add_field(
            name="🚀 Quick Start",
            value="1. Try `/ask What can you help me with?`\n2. Use `/status` to check system health\n3. Create a task with `/create-task`\n4. Start recording with `/start-recording`",
            inline=False
        )
        
        embed.set_footer(text="💡 Use slash commands (/) to see all available options!")
        
        await interaction.response.send_message(embed=embed)
    
    async def _show_ai_help(self, interaction):
        """Show AI commands help"""
        embed = nextcord.Embed(
            title="🧠 AI Commands Help",
            description="Interact with NovaOps AI for questions, brainstorming, and analysis.",
            color=0x00ff00
        )
        
        embed.add_field(
            name="📝 `/ask [question]`",
            value="Ask NovaOps AI any question. The AI has access to your project context and knowledge base.\n\n**Options:**\n• `private` - Make response private (only you see it)\n\n**Examples:**\n• `/ask How is the project progressing?`\n• `/ask What tasks are overdue?`",
            inline=False
        )
        
        embed.add_field(
            name="💬 `/chat [topic]`",
            value="Start an extended conversation with NovaOps AI about a specific topic.\n\n**Example:**\n• `/chat project planning`",
            inline=False
        )
        
        embed.add_field(
            name="🧠 `/brainstorm [topic]`",
            value="Collaborate with AI to brainstorm ideas and solutions.\n\n**Options:**\n• `context` - Additional context or constraints\n\n**Example:**\n• `/brainstorm mobile app features`",
            inline=False
        )
        
        embed.add_field(
            name="📋 `/summarize-meeting [meeting_id]`",
            value="Get AI-generated summary of recorded meetings with action items and decisions.\n\n**Options:**\n• `meeting_id` - Specific meeting (uses latest if not provided)\n\n**Example:**\n• `/summarize-meeting`",
            inline=False
        )
        
        embed.set_footer(text="💡 AI responses are contextual - the more detail you provide, the better the response!")
        
        await interaction.response.send_message(embed=embed)
    
    async def _show_tasks_help(self, interaction):
        """Show task commands help"""
        embed = nextcord.Embed(
            title="📋 Task Management Help",
            description="Create, assign, and track tasks through the NovaOps system.",
            color=0xffaa00
        )
        
        embed.add_field(
            name="✅ `/create-task [description]`",
            value="Create a new task in the system.\n\n**Options:**\n• `priority` - low, medium, high, urgent\n• `assignee` - Person to assign to\n\n**Examples:**\n• `/create-task Fix login bug priority:high`\n• `/create-task Update documentation assignee:Dylan`",
            inline=False
        )
        
        embed.add_field(
            name="👤 `/assign [task_id] [assignee]`",
            value="Assign an existing task to someone.\n\n**Example:**\n• `/assign TASK-001 Dylan`",
            inline=False
        )
        
        embed.add_field(
            name="📋 `/list-tasks`",
            value="View tasks from the system.\n\n**Options:**\n• `status` - all, open, in_progress, completed, blocked\n• `assignee` - Filter by person\n\n**Examples:**\n• `/list-tasks status:open`\n• `/list-tasks assignee:Dylan`",
            inline=False
        )
        
        embed.add_field(
            name="💡 Task Tips",
            value="• Task IDs are generated automatically\n• Use clear, actionable descriptions\n• Set appropriate priorities\n• Tasks integrate with NovaOps AI for context",
            inline=False
        )
        
        await interaction.response.send_message(embed=embed)
    
    async def _show_meetings_help(self, interaction):
        """Show meeting commands help"""
        embed = nextcord.Embed(
            title="🎤 Meeting Tools Help",
            description="Record, transcribe, and analyze meetings with AI-powered insights.",
            color=0xff0000
        )
        
        embed.add_field(
            name="🎙️ `/start-recording [channel]`",
            value="Start recording a voice channel for transcription.\n\n**Options:**\n• `channel` - Voice channel to record (uses your current if not specified)\n\n**Features:**\n• Real-time transcription\n• AI analysis for tasks and decisions\n• Automatic meeting logs\n\n**Example:**\n• `/start-recording`",
            inline=False
        )
        
        embed.add_field(
            name="⏹️ `/stop-recording [channel]`",
            value="Stop recording and get AI-generated analysis.\n\n**What you get:**\n• Full transcript\n• Extracted action items\n• Decisions made\n• Meeting summary\n• Saved to meeting logs\n\n**Example:**\n• `/stop-recording`",
            inline=False
        )
        
        embed.add_field(
            name="📝 `/log [note] [category]`",
            value="Quickly log insights or notes to the knowledge base.\n\n**Categories:**\n• general, idea, task, decision, insight, meeting, reminder\n\n**Examples:**\n• `/log Great idea about mobile features category:idea`\n• `/log Decision to use React category:decision`",
            inline=False
        )
        
        embed.add_field(
            name="📊 `/recording-status`",
            value="Check if there are any active recordings in the server.\n\n**Shows:**\n• Active recording sessions\n• Who started them\n• Which channels are being recorded",
            inline=False
        )
        
        embed.set_footer(text="🎯 Best practices: Speak clearly, use `/log` for quick notes, review summaries after meetings")
        
        await interaction.response.send_message(embed=embed)
    
    async def _show_team_help(self, interaction):
        """Show team commands help"""
        embed = nextcord.Embed(
            title="👥 Team Collaboration Help",
            description="Manage team communication, meetings, and coordination.",
            color=0x9966ff
        )
        
        embed.add_field(
            name="📢 `/notify [message]`",
            value="Send notifications to team members.\n\n**Options:**\n• `priority` - low, normal, high, urgent\n• `channel` - Target channel (uses current if not specified)\n\n**Examples:**\n• `/notify Deployment starts in 10 minutes priority:high`\n• `/notify Daily standup in 5 minutes`",
            inline=False
        )
        
        embed.add_field(
            name="📋 `/standup [date]`",
            value="Create a daily standup template with reactions.\n\n**Features:**\n• Interactive reactions for responses\n• Automatic discussion thread\n• Template for yesterday/today/blockers\n\n**Example:**\n• `/standup 2025-01-15`",
            inline=False
        )
        
        embed.add_field(
            name="📅 `/schedule [title] [datetime]`",
            value="Schedule team meetings or events.\n\n**Options:**\n• `description` - Meeting details\n• `duration` - Duration in minutes (default: 60)\n\n**Features:**\n• Attendance tracking via reactions\n• Logged to team calendar\n\n**Example:**\n• `/schedule Sprint Planning 2025-01-15 14:00 duration:90`",
            inline=False
        )
        
        embed.add_field(
            name="👥 `/team-status`",
            value="Check team member availability and online status.\n\n**Shows:**\n• Online/idle/offline counts\n• Individual member statuses\n• Availability overview",
            inline=False
        )
        
        embed.add_field(
            name="⏰ `/reminder [message] [when]`",
            value="Set team reminders (simplified in demo).\n\n**Example:**\n• `/reminder Code review meeting when:30 minutes`",
            inline=False
        )
        
        await interaction.response.send_message(embed=embed)
    
    async def _show_diagnostics_help(self, interaction):
        """Show diagnostics commands help"""
        embed = nextcord.Embed(
            title="🔧 System Diagnostics Help",
            description="Monitor system health, performance, and troubleshoot issues.",
            color=0x00ffff
        )
        
        embed.add_field(
            name="🔍 `/status [component]`",
            value="Check NovaOps system status.\n\n**Components:**\n• all (default), brain, agents, tasks, ai_monitor, database\n\n**Shows:**\n• Component health\n• Connection status\n• Overall system health percentage\n\n**Examples:**\n• `/status`\n• `/status component:brain`",
            inline=False
        )
        
        embed.add_field(
            name="🏥 `/health-check [deep]`",
            value="Run comprehensive health diagnostics.\n\n**Options:**\n• `deep` - Run extended checks (takes longer)\n\n**Checks:**\n• System connectivity\n• Resource usage\n• File system health\n• Network connectivity (deep mode)\n\n**Example:**\n• `/health-check deep:true`",
            inline=False
        )
        
        embed.add_field(
            name="⚡ `/performance`",
            value="Show system performance metrics.\n\n**Metrics:**\n• Bot latency and uptime\n• CPU, memory, disk usage\n• Command usage statistics\n• Error counts",
            inline=False
        )
        
        embed.add_field(
            name="📝 `/logs [type] [lines]`",
            value="View recent system logs (private response).\n\n**Log Types:**\n• discord, commands, errors, meetings, tasks\n\n**Options:**\n• `lines` - Number of lines (5-50, default: 10)\n\n**Examples:**\n• `/logs type:errors lines:20`\n• `/logs type:commands`",
            inline=False
        )
        
        embed.set_footer(text="🚨 Use diagnostics commands to troubleshoot issues and monitor system health")
        
        await interaction.response.send_message(embed=embed)
    
    @nextcord.slash_command(
        name="examples",
        description="Show example command usage and workflows"
    )
    async def examples_command(
        self,
        interaction: nextcord.Interaction,
        workflow: str = nextcord.SlashOption(
            description="Example workflow to show",
            required=False,
            default="getting_started",
            choices=["getting_started", "meeting_workflow", "task_workflow", "daily_routine"]
        )
    ):
        """Show example workflows and command usage"""
        try:
            log_command_usage(
                str(interaction.user.id),
                interaction.user.display_name,
                f"examples: {workflow}",
                str(interaction.guild_id) if interaction.guild else None
            )
            
            if workflow == "getting_started":
                await self._show_getting_started(interaction)
            elif workflow == "meeting_workflow":
                await self._show_meeting_workflow(interaction)
            elif workflow == "task_workflow":
                await self._show_task_workflow(interaction)
            elif workflow == "daily_routine":
                await self._show_daily_routine(interaction)
                
        except Exception as e:
            log_error("help", e, {"user": str(interaction.user.id), "workflow": workflow})
            await interaction.response.send_message(
                f"❌ Error showing examples: {str(e)[:100]}...",
                ephemeral=True
            )
    
    async def _show_getting_started(self, interaction):
        """Show getting started workflow"""
        embed = nextcord.Embed(
            title="🚀 Getting Started with NovaOps",
            description="Your first steps with the NovaOps Discord Command Center",
            color=0x00ff00
        )
        
        embed.add_field(
            name="1️⃣ Check System Status",
            value="```/status```\nVerify that NovaOps is running and healthy",
            inline=False
        )
        
        embed.add_field(
            name="2️⃣ Ask Your First Question",
            value="```/ask What can you help me with today?```\nStart interacting with NovaOps AI",
            inline=False
        )
        
        embed.add_field(
            name="3️⃣ Create Your First Task",
            value="```/create-task Set up my development environment priority:high```\nAdd tasks to track your work",
            inline=False
        )
        
        embed.add_field(
            name="4️⃣ Try Voice Recording",
            value="```/start-recording```\nJoin a voice channel and test meeting transcription",
            inline=False
        )
        
        embed.add_field(
            name="5️⃣ Log an Insight",
            value="```/log This Discord bot is amazing! category:insight```\nSave important notes to the knowledge base",
            inline=False
        )
        
        embed.set_footer(text="✨ You're ready! Explore more commands with /help [category]")
        
        await interaction.response.send_message(embed=embed)
    
    async def _show_meeting_workflow(self, interaction):
        """Show meeting workflow example"""
        embed = nextcord.Embed(
            title="🎤 Meeting Workflow Example",
            description="Complete workflow for recording and analyzing meetings",
            color=0xff0000
        )
        
        embed.add_field(
            name="Before the Meeting",
            value="```/schedule Sprint Planning 2025-01-15 14:00 duration:90```\nSchedule and notify team members",
            inline=False
        )
        
        embed.add_field(
            name="Start Recording",
            value="```/start-recording```\nJoin voice channel and start transcription",
            inline=False
        )
        
        embed.add_field(
            name="During Meeting",
            value="```/log Great idea about mobile features category:idea```\nCapture key insights in real-time",
            inline=False
        )
        
        embed.add_field(
            name="End Recording",
            value="```/stop-recording```\nStop and get AI analysis with action items",
            inline=False
        )
        
        embed.add_field(
            name="Review Summary",
            value="```/summarize-meeting```\nView detailed meeting analysis and decisions",
            inline=False
        )
        
        embed.add_field(
            name="Create Follow-up Tasks",
            value="```/create-task Implement mobile login feature priority:high assignee:Dylan```\nTurn action items into trackable tasks",
            inline=False
        )
        
        await interaction.response.send_message(embed=embed)
    
    async def _show_task_workflow(self, interaction):
        """Show task management workflow"""
        embed = nextcord.Embed(
            title="📋 Task Management Workflow",
            description="Complete task lifecycle management",
            color=0xffaa00
        )
        
        embed.add_field(
            name="Create Task",
            value="```/create-task Fix user authentication bug priority:urgent```\nAdd new work items with priority",
            inline=False
        )
        
        embed.add_field(
            name="Assign Task",
            value="```/assign TASK-001 Dylan```\nDelegate work to team members",
            inline=False
        )
        
        embed.add_field(
            name="Track Progress",
            value="```/list-tasks status:in_progress assignee:Dylan```\nMonitor active work",
            inline=False
        )
        
        embed.add_field(
            name="Ask AI for Help",
            value="```/ask What's the status of the authentication bug fix?```\nGet AI insights on task progress",
            inline=False
        )
        
        embed.add_field(
            name="Team Coordination",
            value="```/notify Authentication fix is deployed priority:normal```\nUpdate team on task completion",
            inline=False
        )
        
        await interaction.response.send_message(embed=embed)
    
    async def _show_daily_routine(self, interaction):
        """Show daily routine workflow"""
        embed = nextcord.Embed(
            title="📅 Daily Team Routine",
            description="Typical day using NovaOps for team coordination",
            color=0x9966ff
        )
        
        embed.add_field(
            name="Morning Standup",
            value="```/standup```\nStart daily standup with team updates",
            inline=False
        )
        
        embed.add_field(
            name="Check System Health",
            value="```/status```\n```/performance```\nMonitor system health and performance",
            inline=False
        )
        
        embed.add_field(
            name="Review Tasks",
            value="```/list-tasks status:open```\n```/ask What should I prioritize today?```\nPlan daily work with AI assistance",
            inline=False
        )
        
        embed.add_field(
            name="Meeting Recording",
            value="```/start-recording``` → ```/stop-recording```\nCapture important discussions",
            inline=False
        )
        
        embed.add_field(
            name="Quick Updates",
            value="```/log Discovered optimization opportunity category:insight```\nLog discoveries and insights",
            inline=False
        )
        
        embed.add_field(
            name="End of Day",
            value="```/notify Day complete - pushed latest changes priority:low```\nUpdate team on progress",
            inline=False
        )
        
        await interaction.response.send_message(embed=embed)

def setup(bot):
    """Add the cog to the bot"""
    bot.add_cog(HelpCommandsCog(bot)) 