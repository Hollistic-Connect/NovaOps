#!/usr/bin/env python3
"""
NovaOps Discord Bot Installation Script
Automated setup for the Discord Command Center
"""

import os
import sys
import subprocess
from pathlib import Path

def print_header():
    """Print installation header"""
    print("=" * 60)
    print("🤖 NOVAOPS DISCORD COMMAND CENTER INSTALLER")
    print("=" * 60)
    print()

def check_python_version():
    """Check Python version"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required!")
        print(f"   Current version: {sys.version}")
        return False
    
    print(f"✅ Python version: {sys.version.split()[0]}")
    return True

def install_dependencies():
    """Install required dependencies"""
    print("\n📦 Installing dependencies...")
    
    try:
        # Install requirements
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
        ])
        print("✅ Dependencies installed successfully!")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False

def create_directories():
    """Create necessary directories"""
    print("\n📁 Creating directories...")
    
    directories = [
        "logs",
        "logs/meeting_logs",
        "logs/task_logs"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✅ Created: {directory}/")
    
    return True

def setup_environment():
    """Setup environment configuration"""
    print("\n⚙️ Setting up environment...")
    
    env_file = Path(".env")
    
    if env_file.exists():
        print("✅ .env file already exists")
        return True
    
    print("\n📝 Creating .env template...")
    
    env_template = """# NovaOps Discord Bot Configuration
# Copy your Discord bot token here
DISCORD_TOKEN=your_discord_bot_token_here

# Optional: OpenAI API key for transcription
OPENAI_API_KEY=your_openai_api_key_here

# Optional: Guild IDs for faster command sync (comma-separated)
DISCORD_GUILD_IDS=123456789,987654321

# Optional: Logging level
LOG_LEVEL=INFO

# Optional: Enable voice features
VOICE_ENABLED=true
"""
    
    with open(env_file, 'w') as f:
        f.write(env_template)
    
    print("✅ Created .env template")
    print("⚠️  Please edit .env file with your Discord bot token!")
    
    return True

def verify_installation():
    """Verify installation"""
    print("\n🔍 Verifying installation...")
    
    # Check main files exist
    required_files = [
        "bot.py",
        "config.py",
        "requirements.txt",
        "cogs/ai_chat.py",
        "utils/ai_connector.py"
    ]
    
    missing_files = []
    for file_path in required_files:
        if not Path(file_path).exists():
            missing_files.append(file_path)
    
    if missing_files:
        print("❌ Missing required files:")
        for file in missing_files:
            print(f"   - {file}")
        return False
    
    # Test imports
    try:
        import nextcord
        print("✅ nextcord library available")
    except ImportError:
        print("❌ nextcord library not found")
        return False
    
    print("✅ Installation verified!")
    return True

def show_next_steps():
    """Show post-installation instructions"""
    print("\n" + "=" * 60)
    print("🎉 INSTALLATION COMPLETE!")
    print("=" * 60)
    print()
    print("📋 NEXT STEPS:")
    print()
    print("1. 🔑 Get your Discord Bot Token:")
    print("   • Go to https://discord.com/developers/applications")
    print("   • Create a new application or select existing")
    print("   • Go to 'Bot' section")
    print("   • Copy the token")
    print()
    print("2. ⚙️ Configure the bot:")
    print("   • Edit the .env file")
    print("   • Replace 'your_discord_bot_token_here' with your actual token")
    print("   • Optionally add OpenAI API key for transcription")
    print()
    print("3. 🔗 Invite bot to your Discord server:")
    print("   • Go to OAuth2 > URL Generator")
    print("   • Select 'bot' and 'applications.commands' scopes")
    print("   • Select required permissions:")
    print("     - Send Messages")
    print("     - Use Slash Commands")
    print("     - Connect to Voice Channels")
    print("     - Create Public Threads")
    print("     - Add Reactions")
    print()
    print("4. 🚀 Start the bot:")
    print("   python bot.py")
    print()
    print("5. ✅ Test in Discord:")
    print("   /help")
    print("   /status")
    print("   /ask What can you help me with?")
    print()
    print("=" * 60)
    print("📚 Documentation: See README.md for detailed usage")
    print("🆘 Support: Use /help in Discord for command help")
    print("=" * 60)

def main():
    """Main installation function"""
    print_header()
    
    # Check Python version
    if not check_python_version():
        return False
    
    # Install dependencies
    if not install_dependencies():
        return False
    
    # Create directories
    if not create_directories():
        return False
    
    # Setup environment
    if not setup_environment():
        return False
    
    # Verify installation
    if not verify_installation():
        return False
    
    # Show next steps
    show_next_steps()
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n❌ Installation cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Installation failed: {e}")
        sys.exit(1) 