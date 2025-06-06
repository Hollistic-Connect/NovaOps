"""
NovaOps Real Integration
Handles real implementation of NovaOps Discord integration
"""

import asyncio
import logging
from typing import Dict, Any, Optional
from datetime import datetime

import nextcord
from nextcord.ext import commands

from core.brain import get_novaops_brain
from core.memory import get_memory_system
from core.task_manager import get_task_manager
from core.diagnostics_engine import get_diagnostics_engine

logger = logging.getLogger('novaops.integration')

class NovaOpsDiscord:
    """Real NovaOps Discord integration"""
    
    def __init__(self, bot: commands.Bot):
        """Initialize NovaOps Discord integration"""
        self.bot = bot
        self.brain = None
        self.memory = None
        self.task_manager = None
        self.diagnostics = None
        self._ready = asyncio.Event()
        self._init_lock = asyncio.Lock()
        self._init_task = None
        
        # Start initialization
        asyncio.create_task(self._init_components())
    
    async def _init_components(self):
        """Initialize NovaOps components"""
        try:
            async with self._init_lock:
                if self._init_task is not None:
                    await self._init_task
                    return
                
                # Initialize components
                self.brain = await get_novaops_brain()
                self.memory = await get_memory_system()
                self.task_manager = await get_task_manager()
                self.diagnostics = await get_diagnostics_engine()
                
                # Mark as ready
                self._ready.set()
                logger.info("NovaOps Discord integration initialized")
        except Exception as e:
            logger.error(f"Failed to initialize NovaOps components: {e}")
            self._ready.clear()
            raise
    
    async def ensure_ready(self):
        """Ensure components are initialized"""
        if not self._ready.is_set():
            await self._init_components()
        await self._ready.wait()
    
    async def process_command(self, ctx: commands.Context):
        """Process a Discord command"""
        await self.ensure_ready()
        
        try:
            # Record command in memory
            await self.memory.update_system_state({
                "last_command": {
                    "user_id": str(ctx.author.id),
                    "command": ctx.command.name,
                    "timestamp": datetime.now().isoformat()
                }
            })
            
            # Record metrics
            self.diagnostics.record_metric(
                name="command_execution",
                type="command_count",
                value=1,
                metadata={
                    "command": ctx.command.name,
                    "user_id": str(ctx.author.id)
                }
            )
            
        except Exception as e:
            logger.error(f"Error processing command: {e}")
            await ctx.send("❌ An error occurred while processing your command.")
    
    async def process_message(self, message: nextcord.Message):
        """Process a Discord message"""
        await self.ensure_ready()
        
        try:
            # Only process messages in guilds
            if not message.guild:
                return
            
            # Don't process bot messages
            if message.author.bot:
                return
            
            # Record message in memory
            await self.memory.update_system_state({
                "last_message": {
                    "user_id": str(message.author.id),
                    "channel_id": str(message.channel.id),
                    "timestamp": datetime.now().isoformat()
                }
            })
            
            # Record metrics
            self.diagnostics.record_metric(
                name="message_received",
                type="message_count",
                value=1,
                metadata={
                    "channel_id": str(message.channel.id),
                    "user_id": str(message.author.id)
                }
            )
            
        except Exception as e:
            logger.error(f"Error processing message: {e}")
    
    async def get_status(self) -> Dict[str, Any]:
        """Get NovaOps status"""
        await self.ensure_ready()
        
        try:
            # Get component statuses
            brain_status = await self.brain.get_status()
            memory_status = await self.memory.get_latest_snapshot()
            task_status = await self.task_manager.get_task_stats()
            diagnostics_status = self.diagnostics.get_system_summary()
            
            return {
                "timestamp": datetime.now().isoformat(),
                "components": {
                    "brain": brain_status,
                    "memory": memory_status,
                    "tasks": task_status,
                    "diagnostics": diagnostics_status
                },
                "bot": {
                    "latency": self.bot.latency,
                    "guilds": len(self.bot.guilds),
                    "users": len(self.bot.users)
                }
            }
            
        except Exception as e:
            logger.error(f"Error getting status: {e}")
            return {
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def shutdown(self):
        """Shutdown NovaOps integration"""
        try:
            # Save final snapshot
            if self.memory:
                await self.memory.create_system_snapshot({
                    "shutdown": True,
                    "timestamp": datetime.now().isoformat()
                })
            
            # Record shutdown
            if self.diagnostics:
                self.diagnostics.record_metric(
                    name="system_shutdown",
                    type="system_event",
                    value=1
                )
            
            logger.info("NovaOps Discord integration shutdown complete")
            
        except Exception as e:
            logger.error(f"Error during shutdown: {e}")

# Singleton instance
_novaops_instance = None

def get_novaops_discord(bot: Optional[commands.Bot] = None) -> NovaOpsDiscord:
    """Get NovaOps Discord integration instance"""
    global _novaops_instance
    if _novaops_instance is None:
        if bot is None:
            raise ValueError("Bot instance required for initialization")
        _novaops_instance = NovaOpsDiscord(bot)
    return _novaops_instance 