"""
NovaOps Tasks Cog
Handles task creation, assignment, and management commands
"""

import logging
from typing import Optional

import nextcord
from nextcord.ext import commands

from utils.ai_connector import get_ai_connector
from utils.logger import log_command_usage, log_error

logger = logging.getLogger('novaops.discord.cogs.tasks')

class TasksCog(commands.Cog):
    """Task Management Commands"""
    
    def __init__(self, bot):
        """Initialize the Tasks cog"""
        self.bot = bot
        self.ai_connector = get_ai_connector()
        logger.info("✅ Tasks cog initialized")
    
    @nextcord.slash_command(
        name="create-task",
        description="Create a new task in the NovaOps system"
    )
    async def create_task_command(
        self,
        interaction: nextcord.Interaction,
        description: str = nextcord.SlashOption(
            description="Task description",
            required=True
        ),
        priority: str = nextcord.SlashOption(
            description="Task priority",
            required=False,
            default="medium",
            choices=["low", "medium", "high", "urgent"]
        ),
        assignee: str = nextcord.SlashOption(
            description="Person to assign the task to (optional)",
            required=False,
            default=""
        )
    ):
        """Create a new task"""
        try:
            log_command_usage(
                str(interaction.user.id),
                interaction.user.display_name,
                f"create-task: {description[:50]}...",
                str(interaction.guild_id) if interaction.guild else None
            )
            
            await interaction.response.defer()
            
            # Create the task
            result = await self.ai_connector.create_task(
                description=description,
                user_id=str(interaction.user.id),
                priority=priority
            )
            
            if result["success"]:
                # Create success embed
                embed = nextcord.Embed(
                    title="✅ Task Created",
                    description=description,
                    color=0x00ff00
                )
                embed.add_field(
                    name="Priority",
                    value=priority.title(),
                    inline=True
                )
                embed.add_field(
                    name="Creator",
                    value=interaction.user.display_name,
                    inline=True
                )
                embed.add_field(
                    name="Task ID",
                    value=result.get("task_id", "Unknown"),
                    inline=True
                )
                
                if assignee:
                    # Try to assign the task
                    assign_result = await self.ai_connector.assign_task(
                        result.get("task_id", ""),
                        assignee
                    )
                    if assign_result["success"]:
                        embed.add_field(
                            name="Assigned To",
                            value=assignee,
                            inline=True
                        )
                        embed.set_footer(text="Task created and assigned successfully!")
                    else:
                        embed.set_footer(text="Task created but assignment failed")
                else:
                    embed.set_footer(text="Task created - use /assign to assign it")
                
                await interaction.followup.send(embed=embed)
                
                # Log to task file
                await self._log_task_action("created", {
                    "task_id": result.get("task_id"),
                    "description": description,
                    "priority": priority,
                    "creator": interaction.user.display_name,
                    "assignee": assignee
                })
                
            else:
                error_embed = nextcord.Embed(
                    title="❌ Task Creation Failed",
                    description=result["message"],
                    color=0xff0000
                )
                await interaction.followup.send(embed=error_embed, ephemeral=True)
                
        except Exception as e:
            log_error("tasks", e, {"user": str(interaction.user.id), "description": description[:100]})
            await interaction.followup.send(
                f"❌ Error creating task: {str(e)[:100]}...",
                ephemeral=True
            )
    
    @nextcord.slash_command(
        name="assign",
        description="Assign a task to someone"
    )
    async def assign_command(
        self,
        interaction: nextcord.Interaction,
        task_id: str = nextcord.SlashOption(
            description="Task ID to assign",
            required=True
        ),
        assignee: str = nextcord.SlashOption(
            description="Person to assign the task to",
            required=True
        )
    ):
        """Assign a task to someone"""
        try:
            log_command_usage(
                str(interaction.user.id),
                interaction.user.display_name,
                f"assign: {task_id} to {assignee}",
                str(interaction.guild_id) if interaction.guild else None
            )
            
            await interaction.response.defer()
            
            # Assign the task
            result = await self.ai_connector.assign_task(task_id, assignee)
            
            if result["success"]:
                embed = nextcord.Embed(
                    title="✅ Task Assigned",
                    description=f"Task **{task_id}** has been assigned to **{assignee}**",
                    color=0x00ff00
                )
                embed.add_field(
                    name="Assigned By",
                    value=interaction.user.display_name,
                    inline=True
                )
                embed.set_footer(text="Assignment completed successfully!")
                
                await interaction.followup.send(embed=embed)
                
                # Log the assignment
                await self._log_task_action("assigned", {
                    "task_id": task_id,
                    "assignee": assignee,
                    "assigned_by": interaction.user.display_name
                })
                
            else:
                error_embed = nextcord.Embed(
                    title="❌ Assignment Failed",
                    description=result["message"],
                    color=0xff0000
                )
                await interaction.followup.send(embed=error_embed, ephemeral=True)
                
        except Exception as e:
            log_error("tasks", e, {"user": str(interaction.user.id), "task_id": task_id})
            await interaction.followup.send(
                f"❌ Error assigning task: {str(e)[:100]}...",
                ephemeral=True
            )
    
    @nextcord.slash_command(
        name="list-tasks",
        description="List tasks from the NovaOps system"
    )
    async def list_tasks_command(
        self,
        interaction: nextcord.Interaction,
        status: str = nextcord.SlashOption(
            description="Filter by status",
            required=False,
            default="all",
            choices=["all", "open", "in_progress", "completed", "blocked"]
        ),
        assignee: str = nextcord.SlashOption(
            description="Filter by assignee",
            required=False,
            default=""
        )
    ):
        """List tasks"""
        try:
            log_command_usage(
                str(interaction.user.id),
                interaction.user.display_name,
                f"list-tasks: {status}",
                str(interaction.guild_id) if interaction.guild else None
            )
            
            await interaction.response.defer()
            
            # Try to get tasks from NovaOps system
            try:
                # This would connect to the actual task system
                # For now, we'll use a placeholder
                tasks_data = await self._get_tasks_from_system(status, assignee)
                
                embed = nextcord.Embed(
                    title="📋 NovaOps Tasks",
                    color=0x0099ff
                )
                
                if not tasks_data or not tasks_data.get("tasks"):
                    embed.description = "No tasks found matching your criteria."
                    embed.add_field(
                        name="💡 Tip",
                        value="Create a task with `/create-task [description]`",
                        inline=False
                    )
                else:
                    tasks = tasks_data["tasks"][:10]  # Limit to 10 tasks
                    
                    embed.description = f"Found {len(tasks_data['tasks'])} tasks"
                    
                    for i, task in enumerate(tasks, 1):
                        status_emoji = {
                            "open": "🆕",
                            "in_progress": "🔄",
                            "completed": "✅",
                            "blocked": "🚫"
                        }.get(task.get("status", "open"), "📝")
                        
                        priority_emoji = {
                            "low": "🔵",
                            "medium": "🟡",
                            "high": "🟠",
                            "urgent": "🔴"
                        }.get(task.get("priority", "medium"), "🟡")
                        
                        task_text = f"{status_emoji} {priority_emoji} **{task.get('title', 'No title')}**"
                        if task.get("assignee"):
                            task_text += f"\n👤 Assigned to: {task['assignee']}"
                        if task.get("id"):
                            task_text += f"\n🔖 ID: `{task['id']}`"
                        
                        embed.add_field(
                            name=f"Task {i}",
                            value=task_text,
                            inline=True
                        )
                
                embed.set_footer(text=f"Filter: {status} | Requested by {interaction.user.display_name}")
                
                await interaction.followup.send(embed=embed)
                
            except Exception as e:
                # Fallback to reading from log files
                await self._list_tasks_from_logs(interaction, status, assignee)
                
        except Exception as e:
            log_error("tasks", e, {"user": str(interaction.user.id), "status": status})
            await interaction.followup.send(
                f"❌ Error listing tasks: {str(e)[:100]}...",
                ephemeral=True
            )
    
    async def _get_tasks_from_system(self, status: str, assignee: str):
        """Get tasks from the NovaOps task system"""
        # This would interface with the actual NovaOps task manager
        # For now, return a placeholder
        return {
            "tasks": [
                {
                    "id": "TASK-001",
                    "title": "Example task from NovaOps system",
                    "status": "open",
                    "priority": "medium",
                    "assignee": "Dylan"
                }
            ]
        }
    
    async def _list_tasks_from_logs(self, interaction, status: str, assignee: str):
        """Fallback: list tasks from log files"""
        try:
            from pathlib import Path
            import json
            
            task_logs_dir = Path("logs/task_logs")
            
            if not task_logs_dir.exists():
                embed = nextcord.Embed(
                    title="📋 No Tasks Found",
                    description="No task logs found. Create your first task with `/create-task`!",
                    color=0x999999
                )
                await interaction.followup.send(embed=embed)
                return
            
            # Read task log files
            task_files = list(task_logs_dir.glob("*.json"))
            
            if not task_files:
                embed = nextcord.Embed(
                    title="📋 No Tasks Found",
                    description="No tasks found in logs. Use `/create-task` to create one!",
                    color=0x999999
                )
                await interaction.followup.send(embed=embed)
                return
            
            # Load recent tasks
            tasks = []
            for task_file in task_files[-10:]:  # Last 10 files
                try:
                    with open(task_file, 'r', encoding='utf-8') as f:
                        task_data = json.load(f)
                        tasks.append(task_data)
                except:
                    continue
            
            if not tasks:
                embed = nextcord.Embed(
                    title="📋 No Valid Tasks Found",
                    description="Task log files exist but couldn't be read.",
                    color=0x999999
                )
                await interaction.followup.send(embed=embed)
                return
            
            # Create embed
            embed = nextcord.Embed(
                title="📋 Recent Tasks (from logs)",
                description=f"Showing {len(tasks)} recent tasks",
                color=0x0099ff
            )
            
            for i, task in enumerate(tasks[:5], 1):
                task_text = f"📝 {task.get('description', 'No description')}"
                if task.get('priority'):
                    task_text += f"\n🔸 Priority: {task['priority']}"
                if task.get('assignee'):
                    task_text += f"\n👤 Assigned: {task['assignee']}"
                if task.get('creator'):
                    task_text += f"\n👨‍💼 Creator: {task['creator']}"
                
                embed.add_field(
                    name=f"Task {i}",
                    value=task_text,
                    inline=True
                )
            
            embed.set_footer(text="📝 These are from local logs. Use NovaOps system for full features.")
            
            await interaction.followup.send(embed=embed)
            
        except Exception as e:
            logger.error(f"Error reading task logs: {e}")
            await interaction.followup.send(
                "❌ Error reading task logs",
                ephemeral=True
            )
    
    async def _log_task_action(self, action: str, task_data: dict):
        """Log task action to file"""
        try:
            from pathlib import Path
            from datetime import datetime
            import json
            
            logs_dir = Path("logs/task_logs")
            logs_dir.mkdir(parents=True, exist_ok=True)
            
            # Create log entry
            log_entry = {
                "timestamp": datetime.now().isoformat(),
                "action": action,
                "data": task_data
            }
            
            # Save to file
            date_str = datetime.now().strftime("%Y%m%d")
            log_file = logs_dir / f"tasks_{date_str}.jsonl"
            
            with open(log_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(log_entry) + '\n')
            
            logger.info(f"📝 Logged task {action}: {task_data.get('task_id', 'unknown')}")
            
        except Exception as e:
            logger.error(f"Error logging task action: {e}")

def setup(bot):
    """Add the cog to the bot"""
    bot.add_cog(TasksCog(bot)) 