"""
Simple Discord token validation test
"""
import os
from dotenv import load_dotenv
import base64

# Load token from .env
load_dotenv()
token = os.getenv('DISCORD_TOKEN')

print("=== DISCORD TOKEN ANALYSIS ===")
print(f"Token: {token[:20]}...")

if not token:
    print("❌ No token found in .env file")
    exit(1)

# Split token parts
parts = token.split('.')
print(f"\nToken Format:")
print(f"Number of parts: {len(parts)} (should be 3)")
for i, part in enumerate(parts):
    print(f"Part {i+1} length: {len(part)}")

# Try to decode the first part (should be bot ID)
try:
    # Add padding if needed
    padding = 4 - (len(parts[0]) % 4)
    if padding != 4:
        padded = parts[0] + ("=" * padding)
    else:
        padded = parts[0]
    
    # Decode bot ID
    decoded = base64.b64decode(padded)
    bot_id = int.from_bytes(decoded, 'big')
    print(f"\nDecoded Bot ID: {bot_id}")
except Exception as e:
    print(f"\n❌ Error decoding bot ID: {e}")

print("\nToken Validation:")
print("1. First part should be base64 encoded bot ID")
print("2. Second part should be timestamp")
print("3. Third part should be HMAC signature")

print("\nIf token is invalid, please:")
print("1. Go to Discord Developer Portal")
print("2. Select your application")
print("3. Click 'Bot' in left sidebar")
print("4. Click 'Reset Token' to get a new one")
print("5. Make sure all Privileged Intents are enabled")

print("\n" + "="*50)
print("TO GET A VALID DISCORD BOT TOKEN:")
print("="*50)
print("1. Go to https://discord.com/developers/applications")
print("2. Click your application (or create a new one)")
print("3. Go to 'Bot' section in the left menu")
print("4. Click 'Reset Token' to get a new token")
print("5. Copy the new token and update your .env file")
print("6. Make sure the bot has these permissions:")
print("   - Send Messages")
print("   - Use Slash Commands") 
print("   - Connect (for voice)")
print("   - Speak (for voice)")
print("="*50) 