# MystiConnect Voice Commands Guide

This guide explains how to use voice commands with the MystiConnect AI assistant, including the types of commands supported and example phrases.

## Getting Started

1. Start all components using the `TEST_COMPONENTS.bat` script or run them individually in this order:
   - Node.js audio bot (`node_audio_bot.js`)
   - Python audio server (`audio_server.py`)
   - Main Discord bot (`bot.py`)

2. Join a voice channel in Discord by using the `/join` slash command

3. Activate the bot by saying one of the wake words:
   - "Hey Nova"
   - "Nova"
   - "Hey NovaOps"
   - "NovaOps"

4. After the wake word, speak your command (see examples below)

5. Alternatively, use the `/wake` slash command to simulate a voice command without speaking

## Supported Command Types

### Task Management

Create, complete, and list tasks with natural language.

**Examples:**
- "Hey Nova, log task to update the website by Friday"
- "Hey Nova, create a task for Bruce to fix the login page with high priority"
- "Hey Nova, mark the website task as complete"
- "Hey Nova, what are my tasks?"
- "Hey Nova, show Bruce's tasks"

### Meeting Management

Start, stop, and summarize meetings.

**Examples:**
- "Hey Nova, start meeting about project planning"
- "Hey Nova, stop the meeting"
- "Hey Nova, summarize this meeting"
- "Hey Nova, what have we discussed so far?"

### Calendar

View and manage calendar events.

**Examples:**
- "Hey Nova, what's on my calendar for tomorrow?"
- "Hey Nova, what meetings do I have this week?"
- "Hey Nova, when is the next team meeting?"

### Questions

Ask general questions to get answers from the web.

**Examples:**
- "Hey Nova, what is the latest version of Node.js?"
- "Hey Nova, who is the CEO of Microsoft?"
- "Hey Nova, how do I fix CORS errors in React?"

### Search

Search the web for specific information.

**Examples:**
- "Hey Nova, search for React component libraries"
- "Hey Nova, find information about Discord API changes"
- "Hey Nova, look up JavaScript best practices"

## Testing Voice Commands

If you want to test voice commands without speaking, use the `/wake` slash command followed by your command text.

**Examples:**
- `/wake what are my tasks?`
- `/wake start meeting about quarterly planning`
- `/wake search for Node.js audio libraries`

## Troubleshooting

If voice commands aren't working:

1. Check that all three components are running (Node.js, Python audio, Discord bot)
2. Ensure the bot has joined your voice channel with `/join`
3. Speak clearly and wait for the wake word acknowledgment
4. Check the log files in the `logs` directory for errors

## Integration Status

The voice command system integrates with:

- **Notion** for task management (if configured)
- **Google Calendar** for calendar events (if configured)
- **Web Search** for questions and search queries

To use these integrations, update the API tokens in `utils/settings.json`. 