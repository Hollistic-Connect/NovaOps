#!/usr/bin/env python3
"""
NovaOps Duplicate Cleanup Script

This script removes duplicate files from the root directory that are already in NovaOps.
"""

import os
import shutil
from pathlib import Path
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('cleanup')

# Files to delete
FILES_TO_DELETE = [
    "core/brain.py",
    "core/knowledge_manager.py",
    "core/permissions.py",
    "core/memory.py",
    "agents/ai_monitor.py",
    "tests/test_knowledge_manager.py",
    "tests/__init__.py",
    "simple_launcher.py"
]

# Directories to check
DIRS_TO_CHECK = [
    "core",
    "agents",
    "tests"
]

def backup_files(files):
    """Create backups of files before deleting"""
    backup_dir = "backup_files"
    os.makedirs(backup_dir, exist_ok=True)
    
    for file_path in files:
        if os.path.exists(file_path):
            # Create directory structure in backup
            backup_file = os.path.join(backup_dir, file_path)
            os.makedirs(os.path.dirname(backup_file), exist_ok=True)
            
            # Copy file to backup
            shutil.copy2(file_path, backup_file)
            logger.info(f"Backed up {file_path} to {backup_file}")

def delete_files(files):
    """Delete the specified files"""
    for file_path in files:
        if os.path.exists(file_path):
            os.remove(file_path)
            logger.info(f"Deleted {file_path}")
        else:
            logger.warning(f"File not found: {file_path}")

def check_empty_dirs(dirs):
    """Check if directories are empty and remove them if they are"""
    for dir_path in dirs:
        if os.path.exists(dir_path) and os.path.isdir(dir_path):
            if not os.listdir(dir_path):
                os.rmdir(dir_path)
                logger.info(f"Removed empty directory: {dir_path}")

def main():
    """Main function"""
    logger.info("Starting NovaOps duplicate cleanup")
    
    # Check if NovaOps directory exists
    if not os.path.exists("NovaOps"):
        logger.error("NovaOps directory not found. Aborting cleanup.")
        return
    
    # Create backups of files to be deleted
    backup_files(FILES_TO_DELETE)
    
    # Delete files
    delete_files(FILES_TO_DELETE)
    
    # Check for empty directories
    check_empty_dirs(DIRS_TO_CHECK)
    
    logger.info("Cleanup complete")

if __name__ == "__main__":
    main() 