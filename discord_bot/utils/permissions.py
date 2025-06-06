"""
NovaOps Discord Role-Based Access Control
Manages command permissions and role-based access
"""

import logging
from typing import Dict, List, Set, Optional, Union
from enum import Enum
from dataclasses import dataclass
import json
from pathlib import Path

import nextcord
from nextcord.ext import commands

logger = logging.getLogger('novaops.discord.permissions')

class CommandCategory(Enum):
    """Command categories for permission grouping"""
    ADMIN = "admin"
    SYSTEM = "system"
    TASKS = "tasks"
    AI = "ai"
    DIAGNOSTICS = "diagnostics"
    TEAM = "team"
    GENERAL = "general"

@dataclass
class CommandPermission:
    """Permission configuration for a command"""
    name: str
    category: CommandCategory
    required_roles: Set[str]
    required_permissions: Set[str]
    cooldown_seconds: int = 0
    is_restricted: bool = False

class PermissionManager:
    """Manages role-based access control for Discord commands"""
    
    def __init__(self):
        """Initialize permission manager"""
        self.command_permissions: Dict[str, CommandPermission] = {}
        self.role_permissions: Dict[str, Set[str]] = {}
        self.default_permissions: Dict[CommandCategory, Set[str]] = {}
        self.override_roles: Set[str] = set()  # Roles that bypass all restrictions
        
        # Cooldown tracking
        self.command_cooldowns: Dict[str, Dict[int, float]] = {}  # command -> user_id -> last_use_time
        
        # Load configurations
        self.config_dir = Path("config/permissions")
        self.config_dir.mkdir(parents=True, exist_ok=True)
        self._load_configs()
        
        logger.info("Permission manager initialized")
    
    def _load_configs(self) -> None:
        """Load permission configurations from files"""
        try:
            # Load command permissions
            cmd_file = self.config_dir / "command_permissions.json"
            if cmd_file.exists():
                data = json.loads(cmd_file.read_text())
                for cmd_data in data.get("commands", []):
                    self.command_permissions[cmd_data["name"]] = CommandPermission(
                        name=cmd_data["name"],
                        category=CommandCategory(cmd_data["category"]),
                        required_roles=set(cmd_data.get("required_roles", [])),
                        required_permissions=set(cmd_data.get("required_permissions", [])),
                        cooldown_seconds=cmd_data.get("cooldown_seconds", 0),
                        is_restricted=cmd_data.get("is_restricted", False)
                    )
            
            # Load role permissions
            role_file = self.config_dir / "role_permissions.json"
            if role_file.exists():
                data = json.loads(role_file.read_text())
                self.role_permissions = {
                    role: set(perms) for role, perms in data.get("roles", {}).items()
                }
            
            # Load default category permissions
            default_file = self.config_dir / "default_permissions.json"
            if default_file.exists():
                data = json.loads(default_file.read_text())
                self.default_permissions = {
                    CommandCategory(cat): set(perms)
                    for cat, perms in data.get("categories", {}).items()
                }
            
            # Load override roles
            override_file = self.config_dir / "override_roles.json"
            if override_file.exists():
                data = json.loads(override_file.read_text())
                self.override_roles = set(data.get("roles", []))
            
        except Exception as e:
            logger.error(f"Error loading permission configs: {e}")
            # Use default configurations
            self._setup_default_permissions()
    
    def _setup_default_permissions(self) -> None:
        """Setup default permission configurations"""
        # Default command permissions
        self.command_permissions.update({
            "create-task": CommandPermission(
                name="create-task",
                category=CommandCategory.TASKS,
                required_roles={"team_member"},
                required_permissions={"send_messages"},
                cooldown_seconds=5
            ),
            "system-status": CommandPermission(
                name="system-status",
                category=CommandCategory.SYSTEM,
                required_roles={"admin", "moderator"},
                required_permissions={"administrator"},
                is_restricted=True
            )
        })
        
        # Default role permissions
        self.role_permissions.update({
            "admin": {"manage_server", "manage_roles", "manage_channels"},
            "moderator": {"manage_messages", "kick_members"},
            "team_member": {"send_messages", "read_messages"}
        })
        
        # Default category permissions
        self.default_permissions.update({
            CommandCategory.ADMIN: {"administrator"},
            CommandCategory.SYSTEM: {"manage_server"},
            CommandCategory.TASKS: {"send_messages"},
            CommandCategory.GENERAL: set()
        })
        
        # Default override roles
        self.override_roles = {"owner", "admin"}
    
    def save_configs(self) -> None:
        """Save current configurations to files"""
        try:
            # Save command permissions
            cmd_data = {
                "commands": [
                    {
                        "name": cmd.name,
                        "category": cmd.category.value,
                        "required_roles": list(cmd.required_roles),
                        "required_permissions": list(cmd.required_permissions),
                        "cooldown_seconds": cmd.cooldown_seconds,
                        "is_restricted": cmd.is_restricted
                    }
                    for cmd in self.command_permissions.values()
                ]
            }
            (self.config_dir / "command_permissions.json").write_text(
                json.dumps(cmd_data, indent=2)
            )
            
            # Save role permissions
            role_data = {
                "roles": {
                    role: list(perms)
                    for role, perms in self.role_permissions.items()
                }
            }
            (self.config_dir / "role_permissions.json").write_text(
                json.dumps(role_data, indent=2)
            )
            
            # Save default permissions
            default_data = {
                "categories": {
                    cat.value: list(perms)
                    for cat, perms in self.default_permissions.items()
                }
            }
            (self.config_dir / "default_permissions.json").write_text(
                json.dumps(default_data, indent=2)
            )
            
            # Save override roles
            override_data = {"roles": list(self.override_roles)}
            (self.config_dir / "override_roles.json").write_text(
                json.dumps(override_data, indent=2)
            )
            
        except Exception as e:
            logger.error(f"Error saving permission configs: {e}")
    
    def check_permission(
        self,
        member: nextcord.Member,
        command_name: str,
        guild: nextcord.Guild
    ) -> bool:
        """Check if a member has permission to use a command"""
        # Get command permissions
        cmd_perms = self.command_permissions.get(command_name)
        if not cmd_perms:
            # Default to category permissions if command not specifically configured
            return True
        
        # Check override roles
        member_roles = {role.name for role in member.roles}
        if self.override_roles & member_roles:
            return True
        
        # Check required roles
        if cmd_perms.required_roles and not (cmd_perms.required_roles & member_roles):
            return False
        
        # Check required permissions
        if cmd_perms.required_permissions:
            member_perms = {
                name for name, value in member.guild_permissions
                if value
            }
            if not (cmd_perms.required_permissions & member_perms):
                return False
        
        return True
    
    def check_cooldown(self, command_name: str, user_id: int) -> bool:
        """Check if a command is on cooldown for a user"""
        cmd_perms = self.command_permissions.get(command_name)
        if not cmd_perms or not cmd_perms.cooldown_seconds:
            return False
        
        import time
        now = time.time()
        
        if command_name not in self.command_cooldowns:
            self.command_cooldowns[command_name] = {}
        
        last_use = self.command_cooldowns[command_name].get(user_id, 0)
        if now - last_use < cmd_perms.cooldown_seconds:
            return True
        
        self.command_cooldowns[command_name][user_id] = now
        return False
    
    def add_command_permission(
        self,
        name: str,
        category: CommandCategory,
        required_roles: Optional[Set[str]] = None,
        required_permissions: Optional[Set[str]] = None,
        cooldown_seconds: int = 0,
        is_restricted: bool = False
    ) -> None:
        """Add or update a command's permissions"""
        self.command_permissions[name] = CommandPermission(
            name=name,
            category=category,
            required_roles=required_roles or set(),
            required_permissions=required_permissions or set(),
            cooldown_seconds=cooldown_seconds,
            is_restricted=is_restricted
        )
        self.save_configs()
    
    def add_role_permissions(
        self,
        role_name: str,
        permissions: Set[str]
    ) -> None:
        """Add or update a role's permissions"""
        if role_name in self.role_permissions:
            self.role_permissions[role_name].update(permissions)
        else:
            self.role_permissions[role_name] = permissions
        self.save_configs()
    
    def add_override_role(self, role_name: str) -> None:
        """Add a role to the override list"""
        self.override_roles.add(role_name)
        self.save_configs()

def has_permission():
    """Decorator to check command permissions
    
    Example:
        @commands.command()
        @has_permission()
        async def my_command(ctx):
            ...
    """
    async def predicate(ctx: commands.Context) -> bool:
        if not isinstance(ctx.author, nextcord.Member):
            return False
            
        perm_manager = PermissionManager()  # Singleton would be better
        
        # Check permissions
        has_perm = perm_manager.check_permission(
            ctx.author,
            ctx.command.name,
            ctx.guild
        )
        
        if not has_perm:
            await ctx.send(
                "❌ You don't have permission to use this command.",
                ephemeral=True
            )
            return False
        
        # Check cooldown
        on_cooldown = perm_manager.check_cooldown(
            ctx.command.name,
            ctx.author.id
        )
        
        if on_cooldown:
            await ctx.send(
                "⏳ This command is on cooldown. Please wait.",
                ephemeral=True
            )
            return False
        
        return True
    
    return commands.check(predicate)

# Initialize permission manager
_permission_manager = None

def get_permission_manager() -> PermissionManager:
    """Get the global permission manager instance"""
    global _permission_manager
    if _permission_manager is None:
        _permission_manager = PermissionManager()
    return _permission_manager 