"""
NovaOps Tasks Cog
Handles task creation, assignment, and management commands
"""

import logging
from typing import Optional
from datetime import datetime
import asyncio

import nextcord
from nextcord.ext import commands

from core.task_manager import get_task_manager, TaskStatus, TaskPriority
from core.brain import get_novaops_brain
from utils.logger import log_command_usage, log_error
from utils.permissions import has_permission, CommandCategory, get_permission_manager

logger = logging.getLogger('novaops.discord.cogs.tasks')

class TasksCog(commands.Cog):
    """Task Management Commands"""
    
    def __init__(self, bot):
        """Initialize the Tasks cog"""
        self.bot = bot
        self.task_manager = None
        self.brain = None
        self._ready = asyncio.Event()
        self._init_lock = asyncio.Lock()
        self._init_task = None
        
        # Register command permissions
        perm_manager = get_permission_manager()
        perm_manager.add_command_permission(
            "create-task",
            category=CommandCategory.TASKS,
            required_roles={"team_member"},
            required_permissions={"send_messages"},
            cooldown_seconds=5
        )
        perm_manager.add_command_permission(
            "assign",
            category=CommandCategory.TASKS,
            required_roles={"team_member", "team_lead"},
            required_permissions={"send_messages"},
            cooldown_seconds=3
        )
        perm_manager.add_command_permission(
            "list-tasks",
            category=CommandCategory.TASKS,
            required_roles={"team_member"},
            required_permissions={"send_messages"},
            cooldown_seconds=10
        )
        
        logger.info("✅ Tasks cog initialized")
    
    async def ensure_initialized(self):
        """Ensure managers are initialized"""
        if self._ready.is_set():
            return
        
        async with self._init_lock:
            if self._init_task is None:
                self._init_task = asyncio.create_task(self._init_managers())
            
            try:
                await asyncio.wait_for(self._init_task, timeout=30.0)
                await self._ready.wait()
            except asyncio.TimeoutError:
                logger.error("❌ Timeout waiting for managers to initialize")
                raise RuntimeError("Failed to initialize task managers")
            except Exception as e:
                logger.error(f"❌ Error initializing managers: {e}")
                logger.exception(e)
                raise
    
    async def _init_managers(self):
        """Initialize task manager and brain"""
        try:
            self.task_manager = await get_task_manager()
            self.brain = await get_novaops_brain()
            self._ready.set()
            logger.info("✅ Task managers initialized successfully")
        except Exception as e:
            logger.error(f"❌ Failed to initialize managers: {e}")
            logger.exception(e)
            self._ready.clear()
            raise
    
    async def cog_before_invoke(self, ctx: commands.Context):
        """Ensure initialization before any command"""
        await self.ensure_initialized()
    
    @nextcord.slash_command(
        name="create-task",
        description="Create a new task in the NovaOps system"
    )
    @has_permission()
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
        ),
        due_date: str = nextcord.SlashOption(
            description="Due date (YYYY-MM-DD) (optional)",
            required=False,
            default=""
        )
    ):
        """Create a new task"""
        try:
            # Ensure initialization
            await self.ensure_initialized()
            
            log_command_usage(
                str(interaction.user.id),
                interaction.user.display_name,
                f"create-task: {description[:50]}...",
                str(interaction.guild_id) if interaction.guild else None
            )
            
            await interaction.response.defer()
            
            # Parse due date if provided
            parsed_due_date = None
            if due_date:
                try:
                    parsed_due_date = datetime.strptime(due_date, "%Y-%m-%d")
                except ValueError:
                    await interaction.followup.send(
                        "❌ Invalid due date format. Please use YYYY-MM-DD",
                        ephemeral=True
                    )
                    return
            
            # Create task through task manager
            task = await self.task_manager.create_task(
                title=description[:50],  # First 50 chars as title
                description=description,
                priority=TaskPriority(priority),
                assigned_to=assignee if assignee else None,
                due_date=parsed_due_date
            )
            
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
                value=task.id,
                inline=True
            )
            if assignee:
                embed.add_field(
                    name="Assigned To",
                    value=assignee,
                    inline=True
                )
            if parsed_due_date:
                embed.add_field(
                    name="Due Date",
                    value=due_date,
                    inline=True
                )
            
            await interaction.followup.send(embed=embed)
            
        except Exception as e:
            logger.error(f"Error creating task: {e}")
            await interaction.followup.send(
                "❌ An error occurred while creating the task.",
                ephemeral=True
            )
    
    @nextcord.slash_command(
        name="assign",
        description="Assign a task to someone"
    )
    @has_permission()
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
            # Ensure initialization
            await self.ensure_initialized()
            
            log_command_usage(
                str(interaction.user.id),
                interaction.user.display_name,
                f"assign: {task_id} to {assignee}",
                str(interaction.guild_id) if interaction.guild else None
            )
            
            await interaction.response.defer()
            
            # Update task through task manager
            task = await self.task_manager.update_task(
                task_id,
                assigned_to=assignee
            )
            
            if not task:
                await interaction.followup.send(
                    f"❌ Task {task_id} not found",
                    ephemeral=True
                )
                return
            
            embed = nextcord.Embed(
                title="✅ Task Assigned",
                description=f"Task **{task_id}** has been assigned to **{assignee}**",
                color=0x00ff00
            )
            embed.add_field(
                name="Title",
                value=task.title,
                inline=True
            )
            embed.add_field(
                name="Priority",
                value=task.priority.value,
                inline=True
            )
            
            await interaction.followup.send(embed=embed)
            
        except Exception as e:
            logger.error(f"Error assigning task: {e}")
            await interaction.followup.send(
                "❌ An error occurred while assigning the task.",
                ephemeral=True
            )
    
    @nextcord.slash_command(
        name="list-tasks",
        description="List tasks from the NovaOps system"
    )
    @has_permission()
    async def list_tasks_command(
        self,
        interaction: nextcord.Interaction,
        status: str = nextcord.SlashOption(
            description="Filter by status",
            required=False,
            default="all",
            choices=["all", "pending", "in_progress", "completed", "blocked", "overdue"]
        ),
        assignee: str = nextcord.SlashOption(
            description="Filter by assignee",
            required=False,
            default=""
        )
    ):
        """List tasks"""
        try:
            # Ensure initialization
            await self.ensure_initialized()
            
            log_command_usage(
                str(interaction.user.id),
                interaction.user.display_name,
                f"list-tasks: {status}",
                str(interaction.guild_id) if interaction.guild else None
            )
            
            await interaction.response.defer()
            
            # Get tasks from task manager
            if status == "all":
                tasks = await self.task_manager.find_tasks(
                    assigned_to=assignee if assignee else None
                )
            else:
                tasks = await self.task_manager.find_tasks(
                    status=TaskStatus(status),
                    assigned_to=assignee if assignee else None
                )
            
            if not tasks:
                await interaction.followup.send(
                    "No tasks found matching the criteria.",
                    ephemeral=True
                )
                return
            
            # Create embed pages (max 10 tasks per page)
            pages = []
            for i in range(0, len(tasks), 10):
                page_tasks = tasks[i:i+10]
                embed = nextcord.Embed(
                    title="📋 NovaOps Tasks",
                    description=f"Status: {status.title()}" + 
                              (f"\nAssignee: {assignee}" if assignee else ""),
                    color=0x0099ff
                )
                
                for task in page_tasks:
                    embed.add_field(
                        name=f"Task {task.id}",
                        value=f"**{task.title}**\n" +
                              f"Status: {task.status.value}\n" +
                              f"Priority: {task.priority.value}\n" +
                              (f"Assignee: {task.assigned_to}\n" if task.assigned_to else "") +
                              (f"Due: {task.due_date.strftime('%Y-%m-%d')}" if task.due_date else ""),
                        inline=False
                    )
                
                embed.set_footer(text=f"Page {len(pages)+1}/{(len(tasks)+9)//10}")
                pages.append(embed)
            
            # Send paginated response
            if len(pages) == 1:
                await interaction.followup.send(embed=pages[0])
            else:
                # TODO: Implement proper pagination
                await interaction.followup.send(embed=pages[0])
            
        except Exception as e:
            logger.error(f"Error listing tasks: {e}")
            await interaction.followup.send(
                "❌ An error occurred while listing tasks.",
                ephemeral=True
            )

def setup(bot):
    """Add the cog to the bot"""
    bot.add_cog(TasksCog(bot)) 