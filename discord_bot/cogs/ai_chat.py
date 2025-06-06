"""
NovaOps Discord Bot AI Chat Cog
Handles AI chat interactions in Discord
"""

import logging
import asyncio
from typing import Dict, Any, Optional
from datetime import datetime

import nextcord
from nextcord.ext import commands

from core.llm import get_llm_interface
from core.brain import get_novaops_brain
from core.hallucination_manager import get_hallucination_manager, HallucinationType, ConfidenceLevel
from core.memory import get_memory_system
from utils.logger import log_command_usage, log_error

logger = logging.getLogger('novaops.discord.cogs.ai_chat')

class AIChatCog(commands.Cog):
    """AI Chat Commands"""
    
    def __init__(self, bot):
        """Initialize the AI Chat cog"""
        self.bot = bot
        self.llm = None
        self.brain = None
        self.hallucination_manager = None
        self.memory = None
        self._ready = asyncio.Event()
        self._init_lock = asyncio.Lock()
        self._init_task = None
        logger.info("✅ AI Chat cog initialized")
    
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
                raise RuntimeError("Failed to initialize AI managers")
            except Exception as e:
                logger.error(f"❌ Error initializing managers: {e}")
                logger.exception(e)
                raise
    
    async def _init_managers(self):
        """Initialize required managers"""
        try:
            self.llm = await get_llm_interface()
            self.brain = await get_novaops_brain()
            self.hallucination_manager = await get_hallucination_manager()
            self.memory = await get_memory_system()
            self._ready.set()
            logger.info("✅ AI managers initialized successfully")
        except Exception as e:
            logger.error(f"❌ Failed to initialize managers: {e}")
            logger.exception(e)
            self._ready.clear()
            raise
    
    async def cog_before_invoke(self, ctx: commands.Context):
        """Ensure initialization before any command"""
        await self.ensure_initialized()
    
    @nextcord.slash_command(
        name="ask",
        description="Ask NovaOps AI a question"
    )
    async def ask_command(
        self,
        interaction: nextcord.Interaction,
        question: str = nextcord.SlashOption(
            description="Your question for the AI",
            required=True
        ),
        context: str = nextcord.SlashOption(
            description="Additional context (optional)",
            required=False,
            default=""
        )
    ):
        """Ask the AI a question"""
        try:
            # Ensure initialization
            await self.ensure_initialized()
            
            log_command_usage(
                str(interaction.user.id),
                interaction.user.display_name,
                f"ask: {question[:50]}...",
                str(interaction.guild_id) if interaction.guild else None
            )
            
            await interaction.response.defer()
            
            # Create context
            chat_context = {
                'user_id': str(interaction.user.id),
                'username': interaction.user.display_name,
                'channel_id': str(interaction.channel_id),
                'guild_id': str(interaction.guild_id) if interaction.guild else None,
                'timestamp': datetime.now().isoformat(),
                'additional_context': context if context else None
            }
            
            # Check for hallucinations in the question
            hallucination_check = await self.hallucination_manager.check_content(
                content=question,
                context=chat_context
            )
            
            if hallucination_check.detected and hallucination_check.confidence >= ConfidenceLevel.HIGH:
                embed = nextcord.Embed(
                    title="⚠️ Potential Hallucination Detected",
                    description="Your question contains potentially incorrect or hallucinated information.",
                    color=0xff9900
                )
                embed.add_field(
                    name="Details",
                    value=hallucination_check.details,
                    inline=False
                )
                embed.add_field(
                    name="Suggestion",
                    value="Please rephrase your question to be more factual.",
                    inline=False
                )
                await interaction.followup.send(embed=embed, ephemeral=True)
                return
            
            # Get relevant memory context
            memory_context = await self.memory.search_relevant(
                query=question,
                limit=5
            )
            
            # Generate response
            response = await self.llm.generate_with_fallback(
                prompt=question,
                context={
                    **chat_context,
                    'memory': memory_context
                }
            )
            
            # Check response for hallucinations
            response_check = await self.hallucination_manager.check_content(
                content=response,
                context={
                    **chat_context,
                    'is_response': True,
                    'question': question
                }
            )
            
            # Create response embed
            embed = nextcord.Embed(
                title="🤖 NovaOps AI Response",
                description=response,
                color=0x00ff00 if not response_check.detected else 0xff9900
            )
            
            if response_check.detected:
                embed.add_field(
                    name="⚠️ Confidence Warning",
                    value="This response may contain uncertainties. Please verify critical information.",
                    inline=False
                )
                
                if response_check.details:
                    embed.add_field(
                        name="Details",
                        value=response_check.details,
                        inline=False
                    )
            
            # Add context if relevant memory was found
            if memory_context:
                context_text = "Based on:\n" + "\n".join([
                    f"• {mem.get('summary', 'Previous interaction')}"
                    for mem in memory_context[:3]
                ])
                embed.add_field(
                    name="Context Used",
                    value=context_text,
                    inline=False
                )
            
            # Store interaction in memory
            await self.memory.store_interaction(
                user_id=str(interaction.user.id),
                content=question,
                response=response,
                context=chat_context,
                hallucination_check=response_check.to_dict() if response_check else None
            )
            
            await interaction.followup.send(embed=embed)
            
        except Exception as e:
            error_msg = f"Error processing question: {str(e)}"
            log_error("ai_chat", e, {
                "user": str(interaction.user.id),
                "question": question[:100],
                "error": error_msg
            })
            logger.exception(e)
            
            await interaction.followup.send(
                f"❌ {error_msg}",
                ephemeral=True
            )
    
    @nextcord.slash_command(
        name="hallucination-stats",
        description="Get hallucination detection statistics"
    )
    async def hallucination_stats_command(
        self,
        interaction: nextcord.Interaction
    ):
        """Get hallucination detection stats"""
        try:
            # Ensure initialization
            await self.ensure_initialized()
            
            log_command_usage(
                str(interaction.user.id),
                interaction.user.display_name,
                "hallucination-stats",
                str(interaction.guild_id) if interaction.guild else None
            )
            
            await interaction.response.defer()
            
            # Get stats from hallucination manager
            stats = await self.hallucination_manager.get_stats()
            
            embed = nextcord.Embed(
                title="🔍 Hallucination Detection Stats",
                color=0x0099ff
            )
            
            # Total checks
            embed.add_field(
                name="Total Checks",
                value=str(stats['total_checks']),
                inline=True
            )
            
            # Detected hallucinations
            embed.add_field(
                name="Detected",
                value=str(stats['total_detected']),
                inline=True
            )
            
            # Detection rate
            detection_rate = (stats['total_detected'] / stats['total_checks'] * 100) if stats['total_checks'] > 0 else 0
            embed.add_field(
                name="Detection Rate",
                value=f"{detection_rate:.1f}%",
                inline=True
            )
            
            # By type
            type_counts = stats.get('by_type', {})
            type_text = "\n".join([
                f"{htype.title()}: {count}"
                for htype, count in type_counts.items()
            ])
            embed.add_field(
                name="By Type",
                value=type_text or "No data",
                inline=True
            )
            
            # By confidence
            confidence_counts = stats.get('by_confidence', {})
            confidence_text = "\n".join([
                f"{conf.title()}: {count}"
                for conf, count in confidence_counts.items()
            ])
            embed.add_field(
                name="By Confidence",
                value=confidence_text or "No data",
                inline=True
            )
            
            # Recent examples
            if stats.get('recent_examples'):
                examples_text = "\n".join([
                    f"• {example[:100]}..."
                    for example in stats['recent_examples'][:3]
                ])
                embed.add_field(
                    name="Recent Examples",
                    value=examples_text,
                    inline=False
                )
            
            await interaction.followup.send(embed=embed)
            
        except Exception as e:
            error_msg = f"Error getting stats: {str(e)}"
            log_error("ai_chat", e, {
                "user": str(interaction.user.id),
                "error": error_msg
            })
            logger.exception(e)
            
            await interaction.followup.send(
                f"❌ {error_msg}",
                ephemeral=True
            )

def setup(bot):
    """Add the cog to the bot"""
    bot.add_cog(AIChatCog(bot)) 