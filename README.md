# MystiConnect AI

A powerful AI-driven platform that integrates with Discord and other services to provide intelligent automation, monitoring, and management capabilities.

## Features

- Discord Bot Integration
- OpenAI API Integration
- Real-time Monitoring and Diagnostics
- Task Management System
- Memory Management and Knowledge Base
- Security and Permission Management
- Web Dashboard Interface
- Hallucination Detection System

## Prerequisites

- Python 3.8+
- Discord Bot Token
- OpenAI API Key
- Node.js (for web components)
- Git

## Installation

1. Clone the repository:
```bash
git clone [repository-url]
cd MystiConnect-AI
```

2. Create and activate a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
Create a `.env` file in the root directory with:
```
OPENAI_API_KEY=your_openai_api_key
OPENAI_ORG_ID=your_openai_org_id
DISCORD_BOT_TOKEN=your_discord_bot_token
DISCORD_GUILD_ID=your_guild_id
GITHUB_TOKEN=your_github_token
GITHUB_REPO=your_github_repo
NOTION_TOKEN=your_notion_token
NOTION_DATABASE_ID=your_notion_database_id
```

## Usage

1. Start the main application:
```bash
python start_novaops.py
```

2. For development and testing:
```bash
python test_simple.py
```

## Project Structure

- `/agents` - AI agent implementations
- `/config` - Configuration files and settings
- `/core` - Core system functionality
- `/data` - Data storage and management
- `/discord_bot` - Discord bot implementation
- `/integrations` - External service integrations
- `/knowledge` - Knowledge base and documentation
- `/memory` - System memory management
- `/novaops` - NovaOps core functionality
- `/tests` - Test suite
- `/ui` - Web interface components
- `/utils` - Utility functions and helpers

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## License

[Your chosen license]

## Support

[Your support information]