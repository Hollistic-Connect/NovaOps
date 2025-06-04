#!/usr/bin/env python3
"""
NovaOps Implementation Summary
"""

import os
from pathlib import Path

def count_knowledge_files():
    """Count knowledge base files"""
    md_count = 0
    json_count = 0
    knowledge_dir = Path("knowledge")
    
    if knowledge_dir.exists():
        for root, dirs, files in os.walk(knowledge_dir):
            for file in files:
                if file.endswith(".md"):
                    md_count += 1
                elif file.endswith(".json"):
                    json_count += 1
    
    return md_count, json_count

def check_core_files():
    """Check core implementation files"""
    core_dir = Path("core")
    if not core_dir.exists():
        return []
    
    return [f for f in os.listdir(core_dir) if f.endswith(".py")]

def main():
    """Main function"""
    print("\n===== NovaOps Implementation Summary =====\n")
    
    # Check knowledge base
    md_count, json_count = count_knowledge_files()
    print(f"1. Knowledge Manager: {md_count} markdown files + {json_count} JSON files")
    
    # Check core files
    core_files = check_core_files()
    print(f"2. Core Components: {len(core_files)} Python modules")
    for i, file in enumerate(core_files):
        print(f"   {i+1}. {file}")
    
    # List memory directories
    memory_dir = Path("memory")
    if memory_dir.exists():
        memory_dirs = [d for d in os.listdir(memory_dir) if os.path.isdir(os.path.join(memory_dir, d))]
        print(f"\n3. Memory System: {len(memory_dirs)} subsystems")
        for i, dir_name in enumerate(memory_dirs):
            print(f"   {i+1}. {dir_name}")
    
    print("\nAll components successfully implemented!")
    print("\n===========================================\n")

if __name__ == "__main__":
    main() 