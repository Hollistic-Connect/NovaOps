"""
NovaOps Diagnostics Cog
Handles system status, diagnostics, and health checks
"""

import logging
from typing import Optional

import nextcord
from nextcord.ext import commands

from utils.ai_connector import get_ai_connector
from utils.logger import log_command_usage, log_error

logger = logging.getLogger('novaops.discord.cogs.diagnostics')

class DiagnosticsCog(commands.Cog):
    """System Diagnostics and Status Commands"""
    
    def __init__(self, bot):
        """Initialize the Diagnostics cog"""
        self.bot = bot
        self.ai_connector = get_ai_connector()
        logger.info("✅ Diagnostics cog initialized")
    
    @nextcord.slash_command(
        name="status",
        description="Check NovaOps system status"
    )
    async def status_command(
        self,
        interaction: nextcord.Interaction,
        component: str = nextcord.SlashOption(
            description="Specific component to check (optional)",
            required=False,
            default="all",
            choices=["all", "brain", "agents", "tasks", "ai_monitor", "database"]
        )
    ):
        """Check system status"""
        try:
            log_command_usage(
                str(interaction.user.id),
                interaction.user.display_name,
                f"status: {component}",
                str(interaction.guild_id) if interaction.guild else None
            )
            
            await interaction.response.defer()
            
            # Get system status
            status_data = await self.ai_connector.get_system_status()
            
            # Create main embed
            embed = nextcord.Embed(
                title="🔍 NovaOps System Status",
                color=0x00ff00
            )
            
            # Overall system info
            embed.add_field(
                name="🤖 Discord Bot",
                value=f"✅ Online\n🔗 Connected to {len(self.bot.guilds)} servers\n⚡ Latency: {round(self.bot.latency * 1000)}ms",
                inline=True
            )
            
            # Process component statuses
            components = status_data.get("components", {})
            total_components = len(components)
            operational_count = 0
            
            for comp_name, comp_data in components.items():
                if component != "all" and comp_name != component:
                    continue
                
                status_text = comp_data.get("status", "unknown")
                
                if status_text == "operational":
                    status_emoji = "✅"
                    operational_count += 1
                elif status_text == "error":
                    status_emoji = "❌"
                elif status_text == "unavailable":
                    status_emoji = "⚠️"
                else:
                    status_emoji = "❓"
                
                # Component details
                details = comp_data.get("details", {})
                if isinstance(details, dict):
                    detail_text = ""
                    if details.get("name"):
                        detail_text += f"Type: {details['name']}\n"
                    if details.get("agents"):
                        detail_text += f"Agents: {len(details['agents'])}\n"
                else:
                    detail_text = str(details)[:100] if details else "No details"
                
                # Error info
                if comp_data.get("error"):
                    detail_text += f"Error: {comp_data['error'][:100]}..."
                
                embed.add_field(
                    name=f"{status_emoji} {comp_name.replace('_', ' ').title()}",
                    value=detail_text or "No additional info",
                    inline=True
                )
            
            # Overall health
            if total_components > 0:
                health_percentage = (operational_count / total_components) * 100
                if health_percentage >= 80:
                    health_emoji = "🟢"
                    health_color = 0x00ff00
                elif health_percentage >= 50:
                    health_emoji = "🟡"
                    health_color = 0xffaa00
                else:
                    health_emoji = "🔴"
                    health_color = 0xff0000
                
                embed.color = health_color
                embed.add_field(
                    name=f"{health_emoji} System Health",
                    value=f"{operational_count}/{total_components} components operational ({health_percentage:.1f}%)",
                    inline=False
                )
            
            # Add timestamp
            from datetime import datetime
            embed.set_footer(text=f"Status checked at {datetime.now().strftime('%H:%M:%S')}")
            
            await interaction.followup.send(embed=embed)
            
        except Exception as e:
            log_error("diagnostics", e, {"user": str(interaction.user.id), "component": component})
            await interaction.followup.send(
                f"❌ Error checking status: {str(e)[:100]}...",
                ephemeral=True
            )
    
    @nextcord.slash_command(
        name="health-check",
        description="Run a comprehensive health check"
    )
    async def health_check_command(
        self,
        interaction: nextcord.Interaction,
        deep: bool = nextcord.SlashOption(
            description="Run deep diagnostics (takes longer)",
            required=False,
            default=False
        )
    ):
        """Run comprehensive health check"""
        try:
            log_command_usage(
                str(interaction.user.id),
                interaction.user.display_name,
                f"health-check: deep={deep}",
                str(interaction.guild_id) if interaction.guild else None
            )
            
            await interaction.response.defer()
            
            # Create initial embed
            embed = nextcord.Embed(
                title="🏥 Health Check Running...",
                description="Checking system components...",
                color=0x0099ff
            )
            
            await interaction.followup.send(embed=embed)
            
            # Run checks
            health_results = await self._run_health_checks(deep)
            
            # Create results embed
            results_embed = nextcord.Embed(
                title="🏥 Health Check Results",
                color=0x00ff00 if health_results["overall_healthy"] else 0xff0000
            )
            
            # Summary
            passed = health_results["checks_passed"]
            total = health_results["total_checks"]
            results_embed.add_field(
                name="📊 Summary",
                value=f"✅ Passed: {passed}\n❌ Failed: {total - passed}\n📈 Success Rate: {(passed/total)*100:.1f}%",
                inline=True
            )
            
            # Individual check results
            for check_name, result in health_results["checks"].items():
                status_emoji = "✅" if result["passed"] else "❌"
                results_embed.add_field(
                    name=f"{status_emoji} {check_name}",
                    value=result["message"],
                    inline=True
                )
            
            # Recommendations
            if health_results["recommendations"]:
                rec_text = "\n".join([f"• {rec}" for rec in health_results["recommendations"][:5]])
                results_embed.add_field(
                    name="💡 Recommendations",
                    value=rec_text,
                    inline=False
                )
            
            results_embed.set_footer(text=f"Deep scan: {'Yes' if deep else 'No'}")
            
            # Edit the original message
            await interaction.edit_original_message(embed=results_embed)
            
        except Exception as e:
            log_error("diagnostics", e, {"user": str(interaction.user.id), "deep": deep})
            
            error_embed = nextcord.Embed(
                title="❌ Health Check Failed",
                description=f"Error during health check: {str(e)[:200]}...",
                color=0xff0000
            )
            
            try:
                await interaction.edit_original_message(embed=error_embed)
            except:
                await interaction.followup.send(embed=error_embed, ephemeral=True)
    
    @nextcord.slash_command(
        name="logs",
        description="View recent system logs"
    )
    async def logs_command(
        self,
        interaction: nextcord.Interaction,
        log_type: str = nextcord.SlashOption(
            description="Type of logs to view",
            required=False,
            default="discord",
            choices=["discord", "commands", "errors", "meetings", "tasks"]
        ),
        lines: int = nextcord.SlashOption(
            description="Number of lines to show",
            required=False,
            default=10,
            min_value=5,
            max_value=50
        )
    ):
        """View recent logs"""
        try:
            log_command_usage(
                str(interaction.user.id),
                interaction.user.display_name,
                f"logs: {log_type}",
                str(interaction.guild_id) if interaction.guild else None
            )
            
            await interaction.response.defer(ephemeral=True)
            
            # Get logs
            log_content = await self._get_recent_logs(log_type, lines)
            
            if not log_content:
                embed = nextcord.Embed(
                    title="📝 No Logs Found",
                    description=f"No {log_type} logs found.",
                    color=0x999999
                )
                await interaction.followup.send(embed=embed, ephemeral=True)
                return
            
            # Create embed
            embed = nextcord.Embed(
                title=f"📝 Recent {log_type.title()} Logs",
                description=f"Showing last {lines} lines",
                color=0x0099ff
            )
            
            # Split content if too long
            if len(log_content) > 2000:
                log_content = log_content[:2000] + "\n... (truncated)"
            
            embed.add_field(
                name="Log Content",
                value=f"```\n{log_content}\n```",
                inline=False
            )
            
            embed.set_footer(text="📄 Use /logs with different types to view other logs")
            
            await interaction.followup.send(embed=embed, ephemeral=True)
            
        except Exception as e:
            log_error("diagnostics", e, {"user": str(interaction.user.id), "log_type": log_type})
            await interaction.followup.send(
                f"❌ Error retrieving logs: {str(e)[:100]}...",
                ephemeral=True
            )
    
    @nextcord.slash_command(
        name="performance",
        description="Show system performance metrics"
    )
    async def performance_command(
        self,
        interaction: nextcord.Interaction
    ):
        """Show performance metrics"""
        try:
            log_command_usage(
                str(interaction.user.id),
                interaction.user.display_name,
                "performance",
                str(interaction.guild_id) if interaction.guild else None
            )
            
            await interaction.response.defer()
            
            # Get performance metrics
            metrics = await self._get_performance_metrics()
            
            embed = nextcord.Embed(
                title="⚡ Performance Metrics",
                color=0x00ff00
            )
            
            # Bot metrics
            embed.add_field(
                name="🤖 Discord Bot",
                value=f"Latency: {round(self.bot.latency * 1000)}ms\nGuilds: {len(self.bot.guilds)}\nUptime: {metrics['bot_uptime']}",
                inline=True
            )
            
            # System metrics
            embed.add_field(
                name="💻 System",
                value=f"CPU: {metrics['cpu_usage']:.1f}%\nMemory: {metrics['memory_usage']:.1f}%\nDisk: {metrics['disk_usage']:.1f}%",
                inline=True
            )
            
            # Command metrics
            embed.add_field(
                name="📊 Commands",
                value=f"Total: {metrics['total_commands']}\nToday: {metrics['commands_today']}\nErrors: {metrics['command_errors']}",
                inline=True
            )
            
            await interaction.followup.send(embed=embed)
            
        except Exception as e:
            log_error("diagnostics", e, {"user": str(interaction.user.id)})
            await interaction.followup.send(
                f"❌ Error getting performance data: {str(e)[:100]}...",
                ephemeral=True
            )
    
    async def _run_health_checks(self, deep: bool = False) -> dict:
        """Run system health checks"""
        checks = {}
        recommendations = []
        
        # Basic checks
        try:
            # Discord bot check
            checks["Discord Bot"] = {
                "passed": self.bot.is_ready(),
                "message": f"Connected to {len(self.bot.guilds)} guilds"
            }
            
            # AI Connector check
            try:
                status = await self.ai_connector.get_system_status()
                checks["AI Connector"] = {
                    "passed": len(status.get("components", {})) > 0,
                    "message": f"Connected to {len(status.get('components', {}))} components"
                }
            except Exception as e:
                checks["AI Connector"] = {
                    "passed": False,
                    "message": f"Error: {str(e)[:50]}..."
                }
                recommendations.append("Check NovaOps AI system connectivity")
            
            # File system checks
            from pathlib import Path
            logs_dir = Path("logs")
            checks["Log Directory"] = {
                "passed": logs_dir.exists(),
                "message": "Logs directory accessible" if logs_dir.exists() else "Logs directory missing"
            }
            
            if deep:
                # Deep checks
                checks["Memory Usage"] = await self._check_memory_usage()
                checks["Disk Space"] = await self._check_disk_space()
                checks["Network"] = await self._check_network_connectivity()
        
        except Exception as e:
            checks["Health Check System"] = {
                "passed": False,
                "message": f"Error in health check: {str(e)[:50]}..."
            }
        
        # Calculate overall health
        passed_checks = sum(1 for check in checks.values() if check["passed"])
        total_checks = len(checks)
        overall_healthy = passed_checks >= (total_checks * 0.8)  # 80% threshold
        
        return {
            "overall_healthy": overall_healthy,
            "checks_passed": passed_checks,
            "total_checks": total_checks,
            "checks": checks,
            "recommendations": recommendations
        }
    
    async def _check_memory_usage(self) -> dict:
        """Check memory usage"""
        try:
            import psutil
            memory = psutil.virtual_memory()
            usage_percent = memory.percent
            
            return {
                "passed": usage_percent < 90,
                "message": f"Memory usage: {usage_percent:.1f}%"
            }
        except ImportError:
            return {
                "passed": True,
                "message": "psutil not available"
            }
    
    async def _check_disk_space(self) -> dict:
        """Check disk space"""
        try:
            import psutil
            disk = psutil.disk_usage('.')
            usage_percent = (disk.used / disk.total) * 100
            
            return {
                "passed": usage_percent < 95,
                "message": f"Disk usage: {usage_percent:.1f}%"
            }
        except ImportError:
            return {
                "passed": True,
                "message": "psutil not available"
            }
    
    async def _check_network_connectivity(self) -> dict:
        """Check network connectivity"""
        try:
            import aiohttp
            async with aiohttp.ClientSession() as session:
                async with session.get('https://discord.com/api/v10/gateway', timeout=5) as resp:
                    return {
                        "passed": resp.status == 200,
                        "message": f"Discord API: HTTP {resp.status}"
                    }
        except Exception as e:
            return {
                "passed": False,
                "message": f"Network error: {str(e)[:50]}..."
            }
    
    async def _get_recent_logs(self, log_type: str, lines: int) -> str:
        """Get recent logs from files"""
        try:
            from pathlib import Path
            from datetime import datetime
            
            logs_dir = Path("logs")
            
            if log_type == "discord":
                log_file = logs_dir / f"discord_bot_{datetime.now().strftime('%Y%m%d')}.log"
            elif log_type == "commands":
                log_file = logs_dir / f"commands_{datetime.now().strftime('%Y%m')}.log"
            elif log_type == "errors":
                log_file = logs_dir / f"errors_{datetime.now().strftime('%Y%m')}.log"
            else:
                # Try to find any log file matching the type
                log_files = list(logs_dir.glob(f"*{log_type}*.log"))
                if log_files:
                    log_file = max(log_files, key=lambda f: f.stat().st_mtime)
                else:
                    return None
            
            if not log_file.exists():
                return None
            
            # Read last N lines
            with open(log_file, 'r', encoding='utf-8') as f:
                all_lines = f.readlines()
                recent_lines = all_lines[-lines:] if len(all_lines) > lines else all_lines
                return ''.join(recent_lines)
                
        except Exception as e:
            logger.error(f"Error reading logs: {e}")
            return None
    
    async def _get_performance_metrics(self) -> dict:
        """Get system performance metrics"""
        try:
            from datetime import datetime, timedelta
            import psutil
            
            # Bot uptime (simplified)
            uptime = "Unknown"
            
            # System metrics
            cpu_usage = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('.')
            
            # Command metrics (simplified)
            total_commands = 0
            commands_today = 0
            command_errors = 0
            
            # Try to read command logs
            try:
                from pathlib import Path
                logs_dir = Path("logs")
                
                # Count commands from today's command log
                today_log = logs_dir / f"commands_{datetime.now().strftime('%Y%m')}.log"
                if today_log.exists():
                    with open(today_log, 'r', encoding='utf-8') as f:
                        lines = f.readlines()
                        today_str = datetime.now().strftime('%Y-%m-%d')
                        commands_today = sum(1 for line in lines if today_str in line)
                        total_commands = len(lines)
            except:
                pass
            
            return {
                "bot_uptime": uptime,
                "cpu_usage": cpu_usage,
                "memory_usage": memory.percent,
                "disk_usage": (disk.used / disk.total) * 100,
                "total_commands": total_commands,
                "commands_today": commands_today,
                "command_errors": command_errors
            }
            
        except ImportError:
            # Fallback if psutil not available
            return {
                "bot_uptime": "Unknown",
                "cpu_usage": 0,
                "memory_usage": 0,
                "disk_usage": 0,
                "total_commands": 0,
                "commands_today": 0,
                "command_errors": 0
            }

def setup(bot):
    """Add the cog to the bot"""
    bot.add_cog(DiagnosticsCog(bot)) 