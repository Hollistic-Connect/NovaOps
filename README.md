# Discord Bot with Slash Commands

A feature-rich Discord bot built with nextcord, featuring slash commands and modern Discord features.

## Features

- **Slash Commands**: Modern Discord command interface
- **Admin Commands**: Kick, ban, clear messages
- **Utility Commands**: Server info, user info, avatars
- **Help System**: Category-based help command
- **Error Handling**: Comprehensive error handling system
- **Permission System**: Role-based command permissions
- **Embed Messages**: Beautiful formatted responses

## Requirements

- Python 3.8 or higher
- nextcord 2.6.0
- python-dotenv
- Other dependencies in `requirements.txt`

## Setup

1. **Clone the repository**
```bash
git clone <repository-url>
cd <repository-name>
```

2. **Create a virtual environment**
```bash
python -m venv venv
# On Windows
venv\Scripts\activate
# On Unix or MacOS
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure the bot**
- Create a `.env` file in the root directory
- Add your bot token and other configuration:
```env
DISCORD_TOKEN=your_token_here
GUILD_ID=your_guild_id_here
APPLICATION_ID=your_application_id_here
```

5. **Run the bot**
```bash
python bot.py
```

## Command Categories

### Admin Commands
- `/kick`: Kick a member from the server
- `/ban`: Ban a member from the server
- `/clear`: Clear messages from a channel

### Utility Commands
- `/serverinfo`: Get information about the server
- `/userinfo`: Get information about a user
- `/avatar`: Get a user's avatar

### General Commands
- `/help`: Show help information
- `/ping`: Check bot latency
- `/info`: Get bot information

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

If you need help with the bot, feel free to:
- Open an issue
- Join our Discord server
- Contact the maintainers

## Acknowledgments

- [nextcord](https://github.com/nextcord/nextcord) for the Discord API wrapper
- Discord for the platform and API