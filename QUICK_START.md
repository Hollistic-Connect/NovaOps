# NovaOps Discord Bot Quick Start Guide

## 🚀 Getting Started

### Prerequisites
1. Python 3.9 or higher
2. A Discord bot token (get from [Discord Developer Portal](https://discord.com/developers/applications))
3. Git (for cloning the repository)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/your-org/novaops.git
   cd novaops
   ```

2. **Create a virtual environment**
   ```bash
   # Windows
   python -m venv novaops_env
   novaops_env\Scripts\activate

   # Linux/Mac
   python3 -m venv novaops_env
   source novaops_env/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   - Copy `.env.example` to `.env`
   - Fill in your Discord bot token and other required variables
   ```env
   DISCORD_TOKEN=your_bot_token_here
   MISTRAL_API_URL=http://localhost:11434/api/generate
   MISTRAL_MODEL=mistral:7b
   ```

### Starting the Bot

1. **Run the startup script**
   ```bash
   python start_novaops.py
   ```

2. **Verify the bot is running**
   - Check the console output for successful connection
   - The bot should appear online in your Discord server
   - Try the `/help` command to see available commands

## 📝 Available Commands

### Task Management
- `/create-task` - Create a new task
- `/assign` - Assign a task to someone
- `/list-tasks` - List all tasks
- `/complete-task` - Mark a task as completed
- `/task-stats` - View task statistics

### AI Chat
- `/ask` - Ask NovaOps AI a question
- `/hallucination-stats` - View AI response statistics

### Meetings
- `/start-recording` - Start recording a voice channel
- `/stop-recording` - Stop recording and get transcript
- `/recording-status` - Check active recordings
- `/log` - Log an insight or note

## 🔧 Troubleshooting

### Common Issues

1. **Bot won't start**
   - Check if your Discord token is correct
   - Ensure all required environment variables are set
   - Check the logs in `logs/novaops.log`

2. **Commands not working**
   - Ensure the bot has proper permissions in your server
   - Check if slash commands are registered (may take up to an hour)
   - Look for errors in the console output

3. **Voice recording issues**
   - Ensure the bot has voice channel permissions
   - Check if required voice packages are installed
   - Verify the transcriber service is running

### Getting Help

- Check the full documentation in the `docs` directory
- Look for error messages in the logs
- File an issue on GitHub if you find a bug

## 📚 Next Steps

1. **Customize the bot**
   - Add your own commands in new cogs
   - Modify existing command behavior
   - Add more integrations

2. **Monitor and maintain**
   - Check logs regularly
   - Keep dependencies updated
   - Back up your data

3. **Scale up**
   - Add more features
   - Optimize performance
   - Enhance security

## 🔒 Security Notes

1. **Keep your token safe**
   - Never commit your `.env` file
   - Rotate tokens if compromised
   - Use environment-specific tokens

2. **Permissions**
   - Only give the bot permissions it needs
   - Regularly audit bot permissions
   - Monitor bot activity

3. **Data protection**
   - Regularly backup the `data` directory
   - Encrypt sensitive information
   - Follow data retention policies 