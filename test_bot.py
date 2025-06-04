import nextcord
from nextcord.ext import commands
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

print("=== DISCORD BOT TEST ===")

# Enable ALL intents
intents = nextcord.Intents.all()

# Create bot
bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    print(f"\n✅ Bot is ready!")
    print(f"Bot Name: {bot.user}")
    print(f"Bot ID: {bot.user.id}")
    print(f"Connected to {len(bot.guilds)} servers")
    
    # List servers
    print("\nServers:")
    for guild in bot.guilds:
        print(f"- {guild.name} (ID: {guild.id})")
    
    # Exit after successful connection
    await bot.close()

# Get token
token = os.getenv('DISCORD_TOKEN')
if not token:
    print("❌ No token found in .env file!")
    exit(1)

print("\n🔄 Attempting to connect...")
try:
    bot.run(token)
    print("\n✅ Test completed successfully!")
except Exception as e:
    print(f"\n❌ Connection failed: {str(e)}")
    print("\nPlease verify in Discord Developer Portal:")
    print("1. Application is converted to a Bot")
    print("2. Token is from the Bot section")
    print("3. Intents are enabled")
    print("4. Bot is added to a server") 