#!/usr/bin/env python3
"""
Minimal Discord Bot Test
Tests if the token works with a basic nextcord setup
"""

import nextcord
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

print("=== MINIMAL DISCORD BOT TEST ===")
print(f"Token loaded: {'Yes' if os.getenv('DISCORD_TOKEN') else 'No'}")

# Create simple client
intents = nextcord.Intents.default()
intents.message_content = True

client = nextcord.Client(intents=intents)

@client.event
async def on_ready():
    print(f"✅ SUCCESS: {client.user} connected to Discord!")
    print(f"📡 Connected to {len(client.guilds)} servers")
    await client.close()

@client.event
async def on_error(event, *args, **kwargs):
    print(f"❌ Error in {event}: {args}")

# Run the test
if __name__ == '__main__':
    try:
        print("🔄 Attempting to connect...")
        client.run(os.getenv('DISCORD_TOKEN'))
        print("✅ Test completed successfully!")
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        print("\nThis suggests:")
        print("1. Token is invalid/expired")
        print("2. Application is not a proper Bot")
        print("3. Missing required intents") 