#!/usr/bin/env python3
"""
NovaOps Redundant BAT File Cleanup Script

This script removes redundant .bat files based on the cleanup plan.
"""

import os
import shutil
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('cleanup_bat')

# Files to delete based on FILE_CLEANUP_PLAN.md
BAT_FILES_TO_DELETE = [
    "LAUNCH_BOT.bat",
    "SIMPLE_BOT.bat",
    "SIMPLE_DIRECT_START.bat",
    "DIRECT_START.bat",
    "MINIMUM_BOT.bat",
    "SUPER_SIMPLE_BOT.bat",
    "ULTRA_SIMPLE_BOT.bat",
    "CORE_BOT_ONLY.bat",
    "DISCORD_BOT_ONLY.bat",
    "RUN_BASIC_BOT.bat",
    "RUN_BOT.bat",
    "RUN_BOT_CMD.bat",
    "RUN_DISCORD_BOT.bat",
    "RUN_DISCORD_DEBUG.bat",
    "RUN_DISCORD_ONLY.bat",
    "RUN_FIXED.bat",
    "RUN_SIMPLE.bat",
    "RUN_STABLE.bat",
    "START_BOT.bat",
    "START_MYSTICONNECT.bat",
    "INSTALL_BASIC.bat",
    "INSTALL_NODE_DEPS.bat",
    "INSTALL_PYTHON.bat",
    "INSTALL_PYTHON_38.bat",
    "INSTALL_PY_PKGS.bat"
]

# Voice-related files - keep if voice features needed
VOICE_FILES = [
    "INSTALL_PORCUPINE.bat",
    "INSTALL_VOICE.bat",
    "INSTALL_VOICE_PKGS.bat",
    "INSTALL_VOICE_SUPPORT.bat",
    "INSTALL_WAKE_WORD.bat",
    "FIX_VOICE.bat",
    "RUN_PYTHON_AUDIO.bat",
    "PS_START_PYTHON_AUDIO.bat"
]

# Troubleshooting files
TROUBLESHOOTING_FILES = [
    "CLEAR_PORTS.bat",
    "DIAGNOSE_ALL.bat",
    "FIX_PATH_BOT.bat",
    "FIX_PYTHON_ENV.bat",
    "FIX_STRUCTURE.bat",
    "FIX_TOKEN.bat",
    "QUICK_DIAGNOSE.bat",
    "RESET_BOT.bat",
    "RESTORE_ORIGINAL.bat"
]

def backup_files(files):
    """Create backups of files before deleting"""
    backup_dir = "backup_bat_files"
    os.makedirs(backup_dir, exist_ok=True)
    
    backed_up = []
    for file_name in files:
        if os.path.exists(file_name):
            # Copy file to backup
            shutil.copy2(file_name, os.path.join(backup_dir, file_name))
            backed_up.append(file_name)
            logger.info(f"Backed up {file_name}")
    
    return backed_up

def delete_files(files):
    """Delete the specified files"""
    deleted = []
    for file_name in files:
        if os.path.exists(file_name):
            os.remove(file_name)
            deleted.append(file_name)
            logger.info(f"Deleted {file_name}")
    
    return deleted

def main():
    """Main function"""
    logger.info("Starting NovaOps redundant .bat file cleanup")
    
    # Combine all files to process
    all_files = BAT_FILES_TO_DELETE + VOICE_FILES + TROUBLESHOOTING_FILES
    
    # Back up files first
    backed_up = backup_files(all_files)
    logger.info(f"Backed up {len(backed_up)} files to backup_bat_files/")
    
    # Delete redundant bot launchers
    deleted_launchers = delete_files(BAT_FILES_TO_DELETE)
    logger.info(f"Deleted {len(deleted_launchers)} redundant launcher files")
    
    # Ask about voice files
    voice_decision = input("Delete voice-related .bat files? (y/n): ").strip().lower()
    if voice_decision == 'y':
        deleted_voice = delete_files(VOICE_FILES)
        logger.info(f"Deleted {len(deleted_voice)} voice-related files")
    
    # Ask about troubleshooting files
    troubleshooting_decision = input("Delete troubleshooting .bat files? (y/n): ").strip().lower()
    if troubleshooting_decision == 'y':
        deleted_troubleshooting = delete_files(TROUBLESHOOTING_FILES)
        logger.info(f"Deleted {len(deleted_troubleshooting)} troubleshooting files")
    
    logger.info("Cleanup complete")
    logger.info("Remaining files:")
    for file in os.listdir("."):
        if file.endswith(".bat"):
            logger.info(f"  {file}")

if __name__ == "__main__":
    main() 