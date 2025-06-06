"""
Tests for NovaOps Discord Permissions System
"""

import pytest
import asyncio
from unittest.mock import Mock, MagicMock
import nextcord

from discord_bot.utils.permissions import (
    PermissionManager,
    CommandCategory,
    CommandPermission,
    get_permission_manager,
    has_permission
)

@pytest.fixture
def permission_manager():
    """Create a permission manager instance for testing"""
    manager = PermissionManager()
    return manager

@pytest.fixture
def mock_member():
    """Create a mock Discord member for testing"""
    member = Mock(spec=nextcord.Member)
    member.roles = [
        Mock(name="team_member"),
        Mock(name="user")
    ]
    member.guild_permissions = Mock()
    member.guild_permissions.administrator = False
    member.guild_permissions.send_messages = True
    return member

@pytest.fixture
def mock_guild():
    """Create a mock Discord guild for testing"""
    guild = Mock(spec=nextcord.Guild)
    return guild

def test_command_registration(permission_manager):
    """Test command permission registration"""
    # Register a test command
    permission_manager.add_command_permission(
        name="test-command",
        category=CommandCategory.TASKS,
        required_roles={"team_member"},
        required_permissions={"send_messages"},
        cooldown_seconds=5
    )
    
    # Verify command was registered
    assert "test-command" in permission_manager.command_permissions
    cmd = permission_manager.command_permissions["test-command"]
    assert cmd.category == CommandCategory.TASKS
    assert cmd.required_roles == {"team_member"}
    assert cmd.required_permissions == {"send_messages"}
    assert cmd.cooldown_seconds == 5

def test_role_permissions(permission_manager):
    """Test role permission management"""
    # Add role permissions
    permission_manager.add_role_permissions(
        role_name="admin",
        permissions={"manage_server", "manage_roles"}
    )
    
    # Verify permissions
    assert "admin" in permission_manager.role_permissions
    assert permission_manager.role_permissions["admin"] == {"manage_server", "manage_roles"}
    
    # Add more permissions to same role
    permission_manager.add_role_permissions(
        role_name="admin",
        permissions={"manage_channels"}
    )
    
    # Verify permissions were added
    assert "manage_channels" in permission_manager.role_permissions["admin"]

def test_permission_check(permission_manager, mock_member, mock_guild):
    """Test permission checking"""
    # Register command
    permission_manager.add_command_permission(
        name="test-command",
        category=CommandCategory.TASKS,
        required_roles={"team_member"},
        required_permissions={"send_messages"}
    )
    
    # Check permission - should pass
    has_permission = permission_manager.check_permission(
        mock_member,
        "test-command",
        mock_guild
    )
    assert has_permission
    
    # Remove required role
    mock_member.roles = [Mock(name="user")]
    
    # Check permission - should fail
    has_permission = permission_manager.check_permission(
        mock_member,
        "test-command",
        mock_guild
    )
    assert not has_permission

def test_override_roles(permission_manager, mock_member, mock_guild):
    """Test override roles functionality"""
    # Add override role
    permission_manager.add_override_role("admin")
    
    # Register restricted command
    permission_manager.add_command_permission(
        name="restricted-command",
        category=CommandCategory.ADMIN,
        required_roles={"super_admin"},
        required_permissions={"administrator"},
        is_restricted=True
    )
    
    # Check without override role - should fail
    has_permission = permission_manager.check_permission(
        mock_member,
        "restricted-command",
        mock_guild
    )
    assert not has_permission
    
    # Add override role
    mock_member.roles.append(Mock(name="admin"))
    
    # Check with override role - should pass
    has_permission = permission_manager.check_permission(
        mock_member,
        "restricted-command",
        mock_guild
    )
    assert has_permission

def test_cooldown_management(permission_manager):
    """Test command cooldown management"""
    # Register command with cooldown
    permission_manager.add_command_permission(
        name="test-command",
        category=CommandCategory.GENERAL,
        cooldown_seconds=1
    )
    
    # Check cooldown - should be false initially
    on_cooldown = permission_manager.check_cooldown(
        "test-command",
        user_id=123
    )
    assert not on_cooldown
    
    # Use command
    on_cooldown = permission_manager.check_cooldown(
        "test-command",
        user_id=123
    )
    assert on_cooldown
    
    # Wait for cooldown
    import time
    time.sleep(1.1)
    
    # Check cooldown - should be false again
    on_cooldown = permission_manager.check_cooldown(
        "test-command",
        user_id=123
    )
    assert not on_cooldown

def test_permission_persistence(permission_manager):
    """Test permission configuration persistence"""
    # Add test configurations
    permission_manager.add_command_permission(
        name="test-command",
        category=CommandCategory.TASKS,
        required_roles={"team_member"}
    )
    
    permission_manager.add_role_permissions(
        role_name="admin",
        permissions={"manage_server"}
    )
    
    # Save configurations
    permission_manager.save_configs()
    
    # Create new instance
    new_manager = PermissionManager()
    
    # Verify configurations were loaded
    assert "test-command" in new_manager.command_permissions
    assert "admin" in new_manager.role_permissions

def test_default_permissions(permission_manager):
    """Test default permission configurations"""
    # Verify default category permissions
    assert CommandCategory.ADMIN in permission_manager.default_permissions
    assert "administrator" in permission_manager.default_permissions[CommandCategory.ADMIN]
    
    # Verify default role permissions
    assert "admin" in permission_manager.role_permissions
    assert "manage_server" in permission_manager.role_permissions["admin"]

def test_permission_decorator():
    """Test permission decorator functionality"""
    # Create mock context
    ctx = Mock()
    ctx.author = Mock(spec=nextcord.Member)
    ctx.guild = Mock(spec=nextcord.Guild)
    ctx.command = Mock()
    ctx.command.name = "test-command"
    
    # Create decorated function
    @has_permission()
    async def test_command(ctx):
        return True
    
    # Run decorated function
    async def run_test():
        result = await test_command(ctx)
        return result
    
    # Run test
    import asyncio
    loop = asyncio.get_event_loop()
    result = loop.run_until_complete(run_test())
    
    assert result is True

def test_error_handling(permission_manager, mock_member, mock_guild):
    """Test error handling in permissions system"""
    # Test invalid command
    has_permission = permission_manager.check_permission(
        mock_member,
        "nonexistent-command",
        mock_guild
    )
    assert has_permission  # Default to True for unregistered commands
    
    # Test invalid role permissions
    with pytest.raises(ValueError):
        permission_manager.add_role_permissions(
            role_name="",
            permissions=set()
        )
    
    # Test invalid command registration
    with pytest.raises(ValueError):
        permission_manager.add_command_permission(
            name="",
            category="invalid_category"
        )

def test_singleton_manager():
    """Test permission manager singleton"""
    # Get manager instances
    manager1 = get_permission_manager()
    manager2 = get_permission_manager()
    
    # Should be same instance
    assert manager1 is manager2
    
    # Modifications should affect both references
    manager1.add_command_permission(
        name="test-command",
        category=CommandCategory.GENERAL
    )
    
    assert "test-command" in manager2.command_permissions 