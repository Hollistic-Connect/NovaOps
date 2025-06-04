#!/usr/bin/env python
# Discord Token Validation Test

import sys
import os
import json
import logging
from pathlib import Path

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("test_discord_token")

def load_discord_token():
    """Load Discord token from settings.json"""
    try:
        # First try from utils directory
        settings_file = os.path.join("novaops-discord", "utils", "settings.json")
        if os.path.exists(settings_file):
            with open(settings_file, 'r') as f:
                settings = json.load(f)
                token = settings.get("discord", {}).get("token")
                if token:
                    logger.info("✅ Successfully loaded token from settings.json")
                    return token
                else:
                    logger.error("❌ Token not found in settings.json")
                    return None
        else:
            logger.error(f"❌ settings.json not found at {settings_file}")
            return None
    except Exception as e:
        logger.error(f"❌ Error loading settings.json: {str(e)}")
        return None

def validate_token_format(token):
    """Basic validation of Discord token format"""
    if not token:
        return False
        
    # Basic format checks
    if len(token) < 50:
        logger.error(f"❌ Token appears too short ({len(token)} chars)")
        return False
        
    # Check if token has expected parts (typically 3 parts separated by dots)
    parts = token.split('.')
    if len(parts) != 3:
        logger.error(f"❌ Token doesn't have the expected format (should have 3 parts separated by dots)")
        return False
        
    logger.info("✅ Token format appears valid")
    return True

def print_troubleshooting_tips():
    """Print troubleshooting tips for token issues"""
    print("\n=== Discord Token Troubleshooting ===")
    print("1. Ensure your token is correctly copied from the Discord Developer Portal")
    print("2. Check if your token has been reset or expired")
    print("3. Verify the bot is added to your server with the correct permissions")
    print("4. Make sure the token doesn't have extra whitespace or quotes")
    print("\nTo fix the token:")
    print("1. Open novaops-discord/utils/settings.json")
    print("2. Replace the token with a valid one")
    print("3. Save the file and restart the bot")
    print("\nTo get a new token:")
    print("1. Visit https://discord.com/developers/applications")
    print("2. Select your application")
    print("3. Go to the 'Bot' tab")
    print("4. Click 'Reset Token' and copy the new token")

if __name__ == "__main__":
    print("===================================")
    print("  Discord Token Validation Test")
    print("===================================\n")
    
    # Load and validate token
    token = load_discord_token()
    if not token:
        print("\n❌ Failed to load Discord token")
        print_troubleshooting_tips()
        sys.exit(1)
    
    # Display masked token for verification
    masked_token = token[:6] + "..." + token[-6:]
    print(f"Token loaded: {masked_token}")
    
    # Validate token format
    if not validate_token_format(token):
        print("\n❌ Token format validation failed")
        print_troubleshooting_tips()
        sys.exit(1)
        
    print("\n✅ Token format validation passed")
    print("Note: This only verifies the token's format, not its validity with Discord's API.")
    print("To verify the token actually works, use test_discord_bot.py") 