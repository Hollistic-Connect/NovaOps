"""
NovaOps Diagnostics Cog
Handles system health monitoring and diagnostics
"""

import logging
import asyncio
from typing import Dict, Any, Optional
from datetime import datetime, timedelta

import nextcord
from nextcord.ext import commands

from core.diagnostics_engine import get_diagnostics_engine, MetricType, HealthStatus
from core.brain import get_novaops_brain
from utils.logger import log_command_usage, log_error
from utils.permissions import has_permission, CommandCategory, get_permission_manager

logger = logging.getLogger('novaops.discord.cogs.diagnostics')

class DiagnosticsCog(commands.Cog):
    """System Diagnostics Commands"""
    
    def __init__(self, bot):
        """Initialize the Diagnostics cog"""
        self.bot = bot
        self.diagnostics = None
        self.brain = None
        
        # Register command permissions
        perm_manager = get_permission_manager()
        perm_manager.add_command_permission(
            "health",
            category=CommandCategory.DIAGNOSTICS,
            required_roles={"admin", "system_monitor"},
            required_permissions={"administrator"},
            cooldown_seconds=30
        )
        perm_manager.add_command_permission(
            "metrics",
            category=CommandCategory.DIAGNOSTICS,
            required_roles={"admin", "system_monitor"},
            required_permissions={"administrator"},
            cooldown_seconds=30
        )
        perm_manager.add_command_permission(
            "alerts",
            category=CommandCategory.DIAGNOSTICS,
            required_roles={"admin", "system_monitor"},
            required_permissions={"administrator"},
            cooldown_seconds=10
        )
        
        asyncio.create_task(self._init_managers())
        logger.info("✅ Diagnostics cog initialized")
    
    async def _init_managers(self):
        """Initialize required managers"""
        self.diagnostics = await get_diagnostics_engine()
        self.brain = await get_novaops_brain()
    
    @nextcord.slash_command(
        name="health",
        description="Check NovaOps system health"
    )
    @has_permission()
    async def health_command(
        self,
        interaction: nextcord.Interaction,
        component: str = nextcord.SlashOption(
            description="Specific component to check",
            required=False,
            default="all",
            choices=["all", "brain", "memory", "tasks", "security", "llm"]
        )
    ):
        """Check system health"""
        try:
            log_command_usage(
                str(interaction.user.id),
                interaction.user.display_name,
                f"health: {component}",
                str(interaction.guild_id) if interaction.guild else None
            )
            
            await interaction.response.defer()
            
            # Get health status
            health = await self.diagnostics.perform_health_check(component)
            
            # Create embed
            embed = nextcord.Embed(
                title="🏥 System Health Report",
                description=f"Status: **{health.status.value.title()}**",
                color=self._get_health_color(health.status)
            )
            
            # Add component metrics
            for metric_name, metric_value in health.metrics.items():
                if isinstance(metric_value, (int, float)):
                    formatted_value = f"{metric_value:,.2f}" if isinstance(metric_value, float) else f"{metric_value:,}"
                else:
                    formatted_value = str(metric_value)
                
                embed.add_field(
                    name=metric_name.replace('_', ' ').title(),
                    value=formatted_value,
                    inline=True
                )
            
            # Add alerts if any
            alerts = await self.diagnostics.get_active_alerts()
            if alerts:
                alert_text = "\n".join([
                    f"⚠️ {alert['message']}"
                    for alert in alerts[:5]
                ])
                if len(alerts) > 5:
                    alert_text += f"\n...and {len(alerts) - 5} more"
                
                embed.add_field(
                    name="Active Alerts",
                    value=alert_text,
                    inline=False
                )
            
            await interaction.followup.send(embed=embed)
            
        except Exception as e:
            logger.error(f"Error checking health: {e}")
            await interaction.followup.send(
                "❌ An error occurred while checking system health.",
                ephemeral=True
            )
    
    @nextcord.slash_command(
        name="metrics",
        description="View system metrics"
    )
    @has_permission()
    async def metrics_command(
        self,
        interaction: nextcord.Interaction,
        metric_type: str = nextcord.SlashOption(
            description="Type of metrics to view",
            required=False,
            default="system",
            choices=["system", "memory", "performance", "errors"]
        ),
        timeframe: str = nextcord.SlashOption(
            description="Timeframe to view",
            required=False,
            default="1h",
            choices=["15m", "1h", "6h", "24h"]
        )
    ):
        """View system metrics"""
        try:
            log_command_usage(
                str(interaction.user.id),
                interaction.user.display_name,
                f"metrics: {metric_type} {timeframe}",
                str(interaction.guild_id) if interaction.guild else None
            )
            
            await interaction.response.defer()
            
            # Convert timeframe to seconds
            timeframe_seconds = {
                "15m": 900,
                "1h": 3600,
                "6h": 21600,
                "24h": 86400
            }[timeframe]
            
            # Get metrics
            metrics = await self.diagnostics.get_metrics(
                metric_type=MetricType(metric_type),
                timeframe_seconds=timeframe_seconds
            )
            
            # Create embed
            embed = nextcord.Embed(
                title="📊 System Metrics",
                description=f"Type: {metric_type.title()}\nTimeframe: {timeframe}",
                color=0x0099ff
            )
            
            # Add metric fields
            for name, value in metrics.items():
                if isinstance(value, (int, float)):
                    formatted_value = f"{value:,.2f}" if isinstance(value, float) else f"{value:,}"
                else:
                    formatted_value = str(value)
                
                embed.add_field(
                    name=name.replace('_', ' ').title(),
                    value=formatted_value,
                    inline=True
                )
            
            await interaction.followup.send(embed=embed)
            
        except Exception as e:
            logger.error(f"Error getting metrics: {e}")
            await interaction.followup.send(
                "❌ An error occurred while getting system metrics.",
                ephemeral=True
            )
    
    @nextcord.slash_command(
        name="alerts",
        description="View and manage system alerts"
    )
    @has_permission()
    async def alerts_command(
        self,
        interaction: nextcord.Interaction,
        action: str = nextcord.SlashOption(
            description="Action to perform",
            required=False,
            default="view",
            choices=["view", "acknowledge", "history"]
        ),
        alert_id: str = nextcord.SlashOption(
            description="Alert ID (for acknowledge)",
            required=False,
            default=""
        )
    ):
        """View and manage system alerts"""
        try:
            log_command_usage(
                str(interaction.user.id),
                interaction.user.display_name,
                f"alerts: {action}",
                str(interaction.guild_id) if interaction.guild else None
            )
            
            await interaction.response.defer()
            
            if action == "acknowledge" and alert_id:
                # Acknowledge alert
                success = await self.diagnostics.acknowledge_alert(alert_id)
                if success:
                    await interaction.followup.send(
                        f"✅ Alert {alert_id} acknowledged.",
                        ephemeral=True
                    )
                else:
                    await interaction.followup.send(
                        f"❌ Alert {alert_id} not found.",
                        ephemeral=True
                    )
                return
            
            # Get alerts
            if action == "history":
                alerts = await self.diagnostics.get_alert_history()
                title = "Alert History"
            else:
                alerts = await self.diagnostics.get_active_alerts()
                title = "Active Alerts"
            
            if not alerts:
                await interaction.followup.send(
                    "No alerts found.",
                    ephemeral=True
                )
                return
            
            # Create embed pages (max 10 alerts per page)
            pages = []
            for i in range(0, len(alerts), 10):
                page_alerts = alerts[i:i+10]
                embed = nextcord.Embed(
                    title=f"⚠️ {title}",
                    color=0xff9900
                )
                
                for alert in page_alerts:
                    status_emoji = {
                        "critical": "🔴",
                        "warning": "🟡",
                        "info": "🔵"
                    }.get(alert['status'].lower(), "⚪")
                    
                    embed.add_field(
                        name=f"{status_emoji} Alert {alert['id']}",
                        value=f"**{alert['message']}**\n" +
                              f"Component: {alert['component']}\n" +
                              f"Time: {alert['timestamp']}\n" +
                              (f"Acknowledged: {alert['acknowledged_at']}" if alert.get('acknowledged_at') else ""),
                        inline=False
                    )
                
                embed.set_footer(text=f"Page {len(pages)+1}/{(len(alerts)+9)//10}")
                pages.append(embed)
            
            # Send paginated response
            if len(pages) == 1:
                await interaction.followup.send(embed=pages[0])
            else:
                # TODO: Implement proper pagination
                await interaction.followup.send(embed=pages[0])
            
        except Exception as e:
            logger.error(f"Error managing alerts: {e}")
            await interaction.followup.send(
                "❌ An error occurred while managing alerts.",
                ephemeral=True
            )
    
    def _get_health_color(self, status: HealthStatus) -> int:
        """Get embed color based on health status"""
        return {
            HealthStatus.HEALTHY: 0x00ff00,  # Green
            HealthStatus.WARNING: 0xffaa00,  # Orange
            HealthStatus.CRITICAL: 0xff0000,  # Red
            HealthStatus.UNKNOWN: 0x808080   # Gray
        }.get(status, 0x808080)

def setup(bot):
    """Add the cog to the bot"""
    bot.add_cog(DiagnosticsCog(bot)) 