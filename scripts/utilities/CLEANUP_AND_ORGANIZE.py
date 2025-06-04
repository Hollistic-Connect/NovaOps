#!/usr/bin/env python3
"""
NovaOps File Organization and Cleanup Script
This script will organize all scattered files into proper directories
and clean up the project structure.
"""

import os
import shutil
from pathlib import Path
import json
from datetime import datetime

class NovaOpsOrganizer:
    def __init__(self):
        self.root_dir = Path.cwd()
        self.backup_dir = self.root_dir / f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.moves = []
        self.deletes = []
        
    def create_directory_structure(self):
        """Create the proper directory structure"""
        directories = [
            "docs/status_reports",
            "docs/guides",
            "docs/implementation",
            "scripts/launchers",
            "scripts/installers",
            "scripts/diagnostics",
            "scripts/voice",
            "scripts/utilities",
            "tests/unit",
            "tests/integration",
            "config",
            "integrations",
            "server",
            "data/logs",
            "data/archive",
            "backups"
        ]
        
        for dir_path in directories:
            (self.root_dir / dir_path).mkdir(parents=True, exist_ok=True)
            
    def organize_files(self):
        """Organize files into proper directories"""
        
        # File organization mapping
        file_mappings = {
            # Status reports and documentation
            "NOVAOPS_*.md": "docs/status_reports",
            "MYSTICONNECT_*.md": "docs/status_reports",
            "IMPLEMENTATION_*.md": "docs/implementation",
            "MASTER_CAMPAIGN_*.md": "docs/implementation",
            "LLC_AND_CAMPAIGN_*.md": "docs/implementation",
            "*_GUIDE.md": "docs/guides",
            "*_README.md": "docs/guides",
            "FILE_CLEANUP_PLAN.md": "docs/implementation",
            
            # Test files
            "test_*.py": "tests/unit",
            "quick_test_*.py": "tests/integration",
            "check_*.py": "tests/integration",
            
            # Launcher scripts
            "start_*.py": "scripts/launchers",
            "run_*.py": "scripts/launchers",
            "novaops_launcher.py": "scripts/launchers",
            "simple_launcher.py": "scripts/launchers",
            "setup_*.py": "scripts/launchers",
            
            # Batch file organization
            "START_*.bat": "scripts/launchers",
            "RUN_*.bat": "scripts/launchers",
            "INSTALL_*.bat": "scripts/installers",
            "FIX_*.bat": "scripts/diagnostics",
            "DIAGNOSE*.bat": "scripts/diagnostics",
            "UPDATE_*.bat": "scripts/utilities",
            "CLEAR_*.bat": "scripts/utilities",
            "RESET_*.bat": "scripts/utilities",
            "RESTORE_*.bat": "scripts/utilities",
            "*VOICE*.bat": "scripts/voice",
            "*PORCUPINE*.bat": "scripts/voice",
            "*WAKE_WORD*.bat": "scripts/voice",
            
            # PowerShell scripts
            "*.ps1": "scripts/utilities",
            
            # Log files
            "*.log": "data/logs",
            
            # Utility scripts
            "cleanup_*.py": "scripts/utilities",
            "summary.py": "scripts/utilities",
            "fix_*.py": "scripts/utilities",
            "force_*.py": "scripts/utilities",
            
            # Move python installer to installers
            "python-*.exe": "scripts/installers",
        }
        
        # Process each file
        for pattern, target_dir in file_mappings.items():
            if "*" in pattern:
                # Handle wildcards
                if pattern.startswith("*"):
                    files = list(self.root_dir.glob(f"*{pattern[1:]}"))
                elif pattern.endswith("*"):
                    files = list(self.root_dir.glob(f"{pattern[:-1]}*"))
                else:
                    files = list(self.root_dir.glob(pattern))
            else:
                files = [self.root_dir / pattern] if (self.root_dir / pattern).exists() else []
                
            for file_path in files:
                if file_path.is_file() and file_path.parent == self.root_dir:
                    target_path = self.root_dir / target_dir / file_path.name
                    self.moves.append((file_path, target_path))
    
    def identify_duplicates(self):
        """Identify duplicate and redundant files based on the cleanup plan"""
        
        redundant_patterns = [
            # Redundant bot launchers
            "LAUNCH_BOT.bat", "SIMPLE_BOT.bat", "SIMPLE_DIRECT_START.bat",
            "DIRECT_START.bat", "MINIMUM_BOT.bat", "SUPER_SIMPLE_BOT.bat",
            "ULTRA_SIMPLE_BOT.bat", "CORE_BOT_ONLY.bat", "DISCORD_BOT_ONLY.bat",
            "RUN_BASIC_BOT.bat", "RUN_BOT.bat", "RUN_BOT_CMD.bat",
            "RUN_DISCORD_BOT.bat", "RUN_DISCORD_DEBUG.bat", "RUN_FIXED.bat",
            "RUN_SIMPLE.bat", "RUN_STABLE.bat", "START_BOT.bat",
            "START_MYSTICONNECT.bat", "DIRECT_CMD.bat",
            
            # Redundant installation scripts
            "INSTALL_BASIC.bat", "INSTALL_NODE_DEPS.bat", "INSTALL_PYTHON.bat",
            "INSTALL_PYTHON_38.bat", "INSTALL_PY_PKGS.bat",
            
            # Temporary and test files
            "temp_ports.txt", "test_server.js",
        ]
        
        for pattern in redundant_patterns:
            file_path = self.root_dir / pattern
            if file_path.exists():
                self.deletes.append(file_path)
    
    def backup_files(self):
        """Create backups of files before moving/deleting"""
        print(f"Creating backup directory: {self.backup_dir}")
        self.backup_dir.mkdir(exist_ok=True)
        
        # Backup files to be moved
        for src, _ in self.moves:
            if src.exists():
                backup_path = self.backup_dir / src.name
                shutil.copy2(src, backup_path)
                
        # Backup files to be deleted
        for file_path in self.deletes:
            if file_path.exists():
                backup_path = self.backup_dir / file_path.name
                shutil.copy2(file_path, backup_path)
    
    def execute_cleanup(self, dry_run=True):
        """Execute the cleanup operations"""
        
        if dry_run:
            print("\n=== DRY RUN MODE - No files will be moved/deleted ===\n")
        
        # Create directory structure
        print("Creating directory structure...")
        self.create_directory_structure()
        
        # Organize files
        print("\nOrganizing files...")
        self.organize_files()
        
        # Identify duplicates
        print("\nIdentifying duplicates...")
        self.identify_duplicates()
        
        # Show plan
        print(f"\n=== CLEANUP PLAN ===")
        print(f"Total moves: {len(self.moves)}")
        print(f"Total deletes: {len(self.deletes)}")
        
        if self.moves:
            print("\n--- Files to Move ---")
            for src, dst in self.moves[:10]:  # Show first 10
                print(f"  {src.name} -> {dst.parent.relative_to(self.root_dir)}/")
            if len(self.moves) > 10:
                print(f"  ... and {len(self.moves) - 10} more files")
        
        if self.deletes:
            print("\n--- Files to Delete (Redundant) ---")
            for file_path in self.deletes[:10]:  # Show first 10
                print(f"  {file_path.name}")
            if len(self.deletes) > 10:
                print(f"  ... and {len(self.deletes) - 10} more files")
        
        if not dry_run:
            response = input("\nProceed with cleanup? (yes/no): ")
            if response.lower() != 'yes':
                print("Cleanup cancelled.")
                return
            
            # Create backups
            print("\nCreating backups...")
            self.backup_files()
            
            # Execute moves
            print("\nMoving files...")
            for src, dst in self.moves:
                if src.exists():
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.move(str(src), str(dst))
                    print(f"  Moved: {src.name}")
            
            # Execute deletes
            print("\nDeleting redundant files...")
            for file_path in self.deletes:
                if file_path.exists():
                    file_path.unlink()
                    print(f"  Deleted: {file_path.name}")
            
            # Create summary
            self.create_summary()
            print(f"\nCleanup complete! Backup created at: {self.backup_dir}")
        else:
            print("\n*** Run with --execute to perform actual cleanup ***")
    
    def create_summary(self):
        """Create a summary of the cleanup operation"""
        summary = {
            "timestamp": datetime.now().isoformat(),
            "backup_location": str(self.backup_dir),
            "moves": [(str(src), str(dst)) for src, dst in self.moves],
            "deletes": [str(f) for f in self.deletes],
            "total_moves": len(self.moves),
            "total_deletes": len(self.deletes)
        }
        
        summary_path = self.root_dir / "docs" / "cleanup_summary.json"
        summary_path.parent.mkdir(exist_ok=True)
        
        with open(summary_path, 'w') as f:
            json.dump(summary, f, indent=2)
        
        print(f"\nSummary saved to: {summary_path}")

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="NovaOps File Organization and Cleanup")
    parser.add_argument('--execute', action='store_true', 
                       help='Execute the cleanup (default is dry run)')
    
    args = parser.parse_args()
    
    organizer = NovaOpsOrganizer()
    organizer.execute_cleanup(dry_run=not args.execute)

if __name__ == "__main__":
    main() 