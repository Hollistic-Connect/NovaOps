# NovaOps - MystiConnect's AI Business Operations System

NovaOps is a modular AI system designed to autonomously run MystiConnect's business operations across various domains including marketing, legal, financial, and strategic planning.

## Features

- **Discord Integration**: Monitor meetings, transcribe audio, extract action items
- **Task Management**: Create, track, and manage tasks with Notion & Supabase syncing
- **IP Defense**: Generate DMCA notices and monitor trademark violations
- **Crisis Protocol**: Emergency response capabilities and management
- **Ethics Enforcement**: Spiritual alignment verification for company decisions
- **Memory Sharing**: Cross-module memory system for unified AI cognition
- **Enhanced Security**: Token rotation and comprehensive audit trails
- **Hallucination Detection**: Verify AI outputs for factual accuracy and reliability
- **Memory-Backed Hallucination Prevention**: Learn from past hallucinations to prevent future issues

## Requirements

- Python 3.8 or higher
- FFmpeg (for voice processing)
- Discord Bot Token
- Supabase Account (optional, for database)
- Notion API Access (optional, for task management integration)
- Other dependencies in `requirements.txt`

## System Architecture

NovaOps is built with a modular architecture consisting of:

- **Core Modules**: Central components like task manager, memory system, etc.
- **Agents**: Specialized AI roles focused on specific business areas
- **Integrations**: Connections to external services like Discord, Notion, and Supabase
- **Utils**: Shared utilities for file handling, voice processing, etc.

## Module Status

| Module | Status | Description |
|--------|--------|-------------|
| Task Manager | ✅ | Task creation, tracking, with Notion/Supabase sync |
| IP Defense Core | ✅ | DMCA generation and trademark monitoring |
| Crisis Protocol Engine | ✅ | Emergency response management |
| Ethics Enforcement Layer | ✅ | Spiritual alignment verification |
| Discord Voice Processing | ✅ | Whisper transcription integration |
| Memory Sharing System | ✅ | Cross-module memory and state management |
| Enhanced Security | ✅ | Token rotation and audit trails |
| Hallucination Detection | ✅ | AI output verification system |

## Setup

1. **Clone the repository**
```bash
git clone https://github.com/mysticonnect/novaops.git
cd novaops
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

4. **Configure the system**
- Create a `.env` file in the root directory
- Add your configuration:
```env
DISCORD_TOKEN=your_token_here
OPENAI_API_KEY=your_api_key_here
GUILD_ID=your_guild_id_here
SUPABASE_URL=your_supabase_url_here
SUPABASE_KEY=your_supabase_key_here
NOTION_TOKEN=your_notion_token_here
NOTION_DATABASE_ID=your_database_id_here
```

5. **Run the system**
```bash
python start_novaops.py
```

## Docker Deployment

NovaOps can be deployed using Docker:

```bash
docker-compose up -d
```

## Core Components

### Task Management
- Task creation, assignment, and tracking
- Priority-based organization
- Integration with Notion and Supabase
- Automatic synchronization

### Discord Integration
- Voice channel monitoring
- Speech-to-text transcription
- Meeting summarization
- Action item extraction

### IP Defense
- Trademark portfolio management
- IP violation detection and tracking
- DMCA notice generation
- Reporting on IP status

### Crisis Protocol
- Emergency response management
- Team communication templates
- Action item tracking and resolution
- Crisis simulation for training

## Development

### Project Structure

```
novaops/
├── agents/             # Role-specific AI agents
├── automations/        # Scheduled tasks and cron jobs
├── config/             # Configuration files
├── core/               # Core system modules
├── data/               # Persistent storage
├── discord_bot/        # Discord integration
├── docs/               # Documentation
├── integrations/       # External service connectors
├── models/             # Data models
├── tests/              # Test cases
└── utils/              # Utility functions
```

### Testing

Run the test suite with:

```bash
pytest
```

### CI/CD Pipeline

NovaOps includes GitHub Actions for:
- Automated testing
- Linting
- Docker image building
- Deployment to multiple platforms

## License

Proprietary - Copyright (c) 2025 MystiConnect

## Support

If you need help with NovaOps, contact:
- admin@mysticonnect.com
- The MystiConnect support team

## Acknowledgments

- The MystiConnect team for guidance and requirements
- Open source communities for libraries and tools

## Hallucination Detection System

NovaOps includes a sophisticated hallucination detection system that ensures the accuracy and reliability of AI-generated content. This system protects the business from potentially harmful fabrications or inaccuracies.

### Key Components

#### Core Hallucination Detection

- **Multi-strategy detection**: Employs multiple detection methods including fact checking, logical analysis, memory cross-referencing, and pattern matching
- **Confidence scoring**: Assigns confidence levels to detected hallucinations to prioritize fixes
- **Evidence collection**: Captures specific evidence supporting why content is flagged as a hallucination
- **Auto-correction**: Can automatically fix hallucinations when appropriate remediation is available

#### Memory Integration

- **Memory-backed pattern recognition**: Learns from past hallucinations to better identify future issues
- **Cross-module awareness**: Shares knowledge of hallucinations across all NovaOps systems
- **Persistent storage**: Maintains a database of historical hallucinations and their remediation
- **Statistical analysis**: Identifies patterns and trends in hallucination occurrences

#### Hallucination Management

- **Unified API**: Simple interface for detecting and correcting hallucinations in any content
- **Review system**: Allows human review and annotation of detected hallucinations
- **Remediation capabilities**: Fixes hallucinations in context while preserving original meaning
- **Analytics**: Provides insights into hallucination trends and system performance

### Usage

Basic detection:
```python
from core.hallucination_manager import get_hallucination_manager

# Get the singleton instance
manager = get_hallucination_manager()

# Detect hallucinations
records = await manager.detect_hallucinations(content="Text to check for hallucinations")

# Check and fix hallucinations
result = await manager.remediate_content(content="Text to check and fix")
corrected_content = result["remediated_content"]
```

Run the test script to see the system in action:
```bash
python test_hallucination_system.py
```