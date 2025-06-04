#!/usr/bin/env python3
"""
Fix import paths after reorganizing the project structure
"""

import os
import re
from pathlib import Path

# Define import replacements
IMPORT_REPLACEMENTS = [
    # NovaOps imports
    (r'from NovaOps\.core import', 'from core import'),
    (r'from NovaOps\.core\.', 'from core.'),
    (r'from NovaOps\.agents import', 'from agents import'),
    (r'from NovaOps\.agents\.', 'from agents.'),
    (r'from NovaOps\.memory import', 'from memory import'),
    (r'from NovaOps\.memory\.', 'from memory.'),
    (r'from NovaOps\.automations import', 'from automations import'),
    (r'from NovaOps\.automations\.', 'from automations.'),
    (r'from NovaOps\.discord import', 'from discord import'),
    (r'from NovaOps\.discord\.', 'from discord.'),
    (r'from NovaOps\.training import', 'from training import'),
    (r'from NovaOps\.training\.', 'from training.'),
    (r'from NovaOps\.knowledge import', 'from knowledge import'),
    (r'from NovaOps\.knowledge\.', 'from knowledge.'),
    (r'import NovaOps\.', 'import '),
    
    # Task manager specific
    (r'from core.task_manager import', 'from core.task_manager import'),
    (r'import core.task_manager', 'import core.task_manager'),
]

def fix_imports_in_file(file_path):
    """Fix imports in a single Python file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        # Apply all replacements
        for pattern, replacement in IMPORT_REPLACEMENTS:
            content = re.sub(pattern, replacement, content)
        
        # Only write if changes were made
        if content != original_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"✅ Fixed imports in: {file_path}")
            return True
        
        return False
    except Exception as e:
        print(f"❌ Error processing {file_path}: {e}")
        return False

def main():
    """Main function to fix all imports"""
    print("🔧 Fixing import paths in Python files...")
    
    # Directories to process
    directories = [
        'core',
        'agents', 
        'memory',
        'automations',
        'discord',
        'training',
        'scripts',
        'tests',
        'integrations',
        'novaops-discord',
    ]
    
    fixed_count = 0
    total_count = 0
    
    for directory in directories:
        if not os.path.exists(directory):
            continue
            
        for root, dirs, files in os.walk(directory):
            # Skip certain directories
            if '__pycache__' in root or 'node_modules' in root or '_deprecated' in root:
                continue
                
            for file in files:
                if file.endswith('.py'):
                    file_path = os.path.join(root, file)
                    total_count += 1
                    if fix_imports_in_file(file_path):
                        fixed_count += 1
    
    # Also fix root level Python files
    root_files = ['start_novaops.py', 'web_dashboard.py']
    for file in root_files:
        if os.path.exists(file):
            total_count += 1
            if fix_imports_in_file(file):
                fixed_count += 1
    
    print(f"\n✨ Import fix complete!")
    print(f"📊 Fixed {fixed_count} out of {total_count} Python files")

if __name__ == "__main__":
    main() 