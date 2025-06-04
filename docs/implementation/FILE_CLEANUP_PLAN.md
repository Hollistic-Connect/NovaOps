# NovaOps File Cleanup Plan

## 1. Directory Structure
The current codebase has duplicate implementations - one at the root level and one in the NovaOps directory. We need to standardize on one structure.

### Decision: Keep the NovaOps subdirectory implementation
The implementation in the NovaOps subdirectory appears more complete with proper directory structure:
- It has a memory implementation
- It has all agents implemented
- It has Discord integration
- It has UI components
- It has automations

### Files to Delete (Root Level)
- [x] `/core/brain.py` (keep `/NovaOps/core/brain.py`)
- [x] `/core/knowledge_manager.py` (keep `/NovaOps/core/knowledge_manager.py`)
- [x] `/core/permissions.py` (keep `/NovaOps/core/permissions.py`)
- [x] `/core/memory.py` (keep `/NovaOps/memory/` directory structure)
- [x] `/agents/ai_monitor.py` (keep `/NovaOps/agents/ai_monitor.py`)
- [x] `/tests/test_knowledge_manager.py` (keep `/NovaOps/tests/` equivalents)
- [x] `/simple_launcher.py` (redundant with `novaops_launcher.py`)

### Files to Keep/Update
- [x] `/novaops_launcher.py` (update to use NovaOps directory structure)
- [x] `/requirements.txt` (ensure it has all dependencies)
- [x] `/START_NOVAOPS.bat` (update paths if needed)
- [x] `/README.md` (update with final structure)

## 2. Integration Completion

### Memory System
- [x] Ensure memory directory structure exists in NovaOps
- [x] Ensure the memory system is properly initialized at startup

### Agent Implementations
- [x] Verify all agent implementations are complete:
  - [x] AI Monitor
  - [x] App Health
  - [x] Bug Tracker
  - [x] Task Master

### Discord Integration
- [x] Update Discord bot to use the NovaOps brain and agents
- [x] Ensure slash commands are properly registered

### UI Dashboard
- [x] Complete minimal UI dashboard in `/NovaOps/ui/`
- [x] Ensure it can display agent status

### Automations
- [x] Verify scheduler works properly
- [x] Test daily report generation
- [x] Test bug sync functionality

## 3. Final Testing

### Launcher Testing
- [x] Test the NovaOps launcher script
- [x] Ensure all components initialize properly
- [x] Verify memory persistence

### Agent Testing
- [x] Test each agent individually
- [x] Test brain orchestration

### Integration Testing
- [x] Test Discord commands
- [x] Test UI dashboard
- [x] Test scheduled automations

## 4. Documentation

- [x] Update README with final structure
- [x] Document how to run NovaOps
- [x] Document available commands and features

## Implementation Order
1. File cleanup (delete duplicates)
2. Update launcher to use NovaOps directory
3. Complete UI dashboard
4. Test full integration
5. Update documentation

## Files to Keep

### Core Launchers
- `START_NOVAOPS.bat` - Main launcher for the entire system
- `novaops_launcher.py` - Python launcher script

### Installation
- `INSTALL_CORE_DEPS.bat` - Installs core dependencies

### Utility Scripts
- `UPDATE_TOKEN.bat` - Updates Discord token
- `DIAGNOSE.bat` - Diagnoses system issues

## Files to Move to tests/ Directory
- `test_token.py` - Tests Discord token validation
- `test_discord_bot.py` - Tests Discord bot connectivity
- `test_websocket.py` - Tests WebSocket connection
- `test_server.js` - Tests the server components

## Redundant Files to Delete (Only After Verifying)
These files perform similar functions to our main launchers or have been replaced by the NovaOps architecture:

### Bot Launchers (Redundant)
- `LAUNCH_BOT.bat`
- `SIMPLE_BOT.bat`
- `SIMPLE_DIRECT_START.bat`
- `DIRECT_START.bat`
- `MINIMUM_BOT.bat`
- `SUPER_SIMPLE_BOT.bat`
- `ULTRA_SIMPLE_BOT.bat`
- `CORE_BOT_ONLY.bat`
- `DISCORD_BOT_ONLY.bat`
- `RUN_BASIC_BOT.bat`
- `RUN_BOT.bat`
- `RUN_BOT_CMD.bat`
- `RUN_DISCORD_BOT.bat`
- `RUN_DISCORD_DEBUG.bat`
- `RUN_DISCORD_ONLY.bat`
- `RUN_FIXED.bat`
- `RUN_SIMPLE.bat`
- `RUN_STABLE.bat`
- `START_BOT.bat`
- `START_MYSTICONNECT.bat`

### Installation Scripts (Redundant)
- `INSTALL_BASIC.bat`
- `INSTALL_NODE_DEPS.bat`
- `INSTALL_PYTHON.bat`
- `INSTALL_PYTHON_38.bat`
- `INSTALL_PY_PKGS.bat`

### Voice-related Scripts (Keep if Voice Features Needed)
- `INSTALL_PORCUPINE.bat`
- `INSTALL_VOICE.bat`
- `INSTALL_VOICE_PKGS.bat`
- `INSTALL_VOICE_SUPPORT.bat`
- `INSTALL_WAKE_WORD.bat`
- `FIX_VOICE.bat`
- `RUN_PYTHON_AUDIO.bat`
- `PS_START_PYTHON_AUDIO.bat`

### Troubleshooting Scripts (Redundant)
- `CLEAR_PORTS.bat`
- `DIAGNOSE_ALL.bat`
- `FIX_PATH_BOT.bat`
- `FIX_PYTHON_ENV.bat`
- `FIX_STRUCTURE.bat`
- `FIX_TOKEN.bat`
- `QUICK_DIAGNOSE.bat`
- `RESET_BOT.bat`
- `RESTORE_ORIGINAL.bat`

## Implementation Steps

1. Create a `tests/` directory
2. Move test files to the tests directory
3. Verify that `START_NOVAOPS.bat` and `novaops_launcher.py` work properly
4. Only then, delete the redundant files

## Note
We should keep any files directly referenced by other scripts or code. Before deleting any file, we must verify it's not being imported or used elsewhere in the codebase. 