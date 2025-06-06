"""
NovaOps API Configuration

This module handles API configuration and health checks for external services.
"""

import os
import json
import aiohttp
import logging
from typing import Dict, List, Optional, Any
from pathlib import Path

logger = logging.getLogger(__name__)

def get_api_config() -> Dict[str, Any]:
    """Get API configuration from environment or config file"""
    config = {
        'openai': {
            'api_key': os.getenv('OPENAI_API_KEY'),
            'organization': os.getenv('OPENAI_ORG_ID'),
            'base_url': 'https://api.openai.com/v1'
        },
        'discord': {
            'token': os.getenv('DISCORD_BOT_TOKEN'),
            'guild_id': os.getenv('DISCORD_GUILD_ID')
        },
        'github': {
            'token': os.getenv('GITHUB_TOKEN'),
            'repo': os.getenv('GITHUB_REPO')
        },
        'notion': {
            'token': os.getenv('NOTION_TOKEN'),
            'database_id': os.getenv('NOTION_DATABASE_ID')
        }
    }
    
    # Load from config file if exists
    config_path = Path('config/api_config.json')
    if config_path.exists():
        with open(config_path) as f:
            file_config = json.load(f)
            # Update config with file values
            for service, settings in file_config.items():
                if service in config:
                    config[service].update(settings)
    
    return config

async def check_apis() -> Dict[str, bool]:
    """Check health/availability of configured APIs"""
    config = get_api_config()
    status = {}
    
    async with aiohttp.ClientSession() as session:
        # Check OpenAI
        try:
            headers = {
                'Authorization': f"Bearer {config['openai']['api_key']}",
                'OpenAI-Organization': config['openai']['organization']
            }
            async with session.get(f"{config['openai']['base_url']}/models", headers=headers) as resp:
                status['openai'] = resp.status == 200
        except Exception as e:
            logger.error(f"OpenAI API check failed: {e}")
            status['openai'] = False
        
        # Check Discord
        try:
            headers = {'Authorization': f"Bot {config['discord']['token']}"}
            async with session.get('https://discord.com/api/v10/users/@me', headers=headers) as resp:
                status['discord'] = resp.status == 200
        except Exception as e:
            logger.error(f"Discord API check failed: {e}")
            status['discord'] = False
        
        # Check GitHub
        try:
            headers = {'Authorization': f"token {config['github']['token']}"}
            async with session.get('https://api.github.com/user', headers=headers) as resp:
                status['github'] = resp.status == 200
        except Exception as e:
            logger.error(f"GitHub API check failed: {e}")
            status['github'] = False
        
        # Check Notion
        try:
            headers = {
                'Authorization': f"Bearer {config['notion']['token']}",
                'Notion-Version': '2022-06-28'
            }
            async with session.get('https://api.notion.com/v1/users/me', headers=headers) as resp:
                status['notion'] = resp.status == 200
        except Exception as e:
            logger.error(f"Notion API check failed: {e}")
            status['notion'] = False
    
    return status