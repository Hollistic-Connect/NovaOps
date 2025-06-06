"""
NovaOps Bug Sync

Synchronizes bug reports across different systems (GitHub, Jira, etc.)
"""

import os
import sys
import logging
import asyncio
from datetime import datetime
from typing import Dict, Any, List, Optional
from pathlib import Path

# Configure logging
logger = logging.getLogger("novaops.automations.bug_sync")

# Add parent directory to Python path for imports
bug_sync_dir = os.path.dirname(os.path.abspath(__file__))
novaops_dir = os.path.dirname(bug_sync_dir)
root_dir = os.path.dirname(novaops_dir)
sys.path.insert(0, root_dir)

try:
    from core import brain
    from agents import bug_tracker
except ImportError as e:
    logger.error(f"Failed to import NovaOps components: {str(e)}")

async def sync_bugs() -> Dict[str, Any]:
    """Synchronize bug reports across systems
    
    Returns:
        Sync results dictionary
    """
    logger.info("Starting bug sync")
    
    results = {
        "timestamp": datetime.now().isoformat(),
        "synced": 0,
        "errors": 0,
        "details": []
    }
    
    try:
        # Get bugs from bug tracker
        bugs = await bug_tracker.list_bugs()
        
        # Process each repository
        for repo_id, repo_data in bugs.get("repositories", {}).items():
            try:
                # Get bugs from external system
                external_bugs = await bug_tracker.get_external_bugs(repo_id)
                
                # Compare and sync
                for bug in repo_data.get("open_issues", []):
                    try:
                        # Find matching external bug
                        external_bug = next(
                            (b for b in external_bugs if b["id"] == bug["external_id"]),
                            None
                        )
                        
                        if external_bug:
                            # Update bug status
                            await bug_tracker.update_bug(
                                bug["id"],
                                status=external_bug["status"],
                                priority=external_bug["priority"]
                            )
                            results["synced"] += 1
                            results["details"].append({
                                "bug_id": bug["id"],
                                "repo": repo_id,
                                "action": "updated"
                            })
                    except Exception as e:
                        logger.error(f"Failed to sync bug {bug['id']}: {e}")
                        results["errors"] += 1
                        results["details"].append({
                            "bug_id": bug["id"],
                            "repo": repo_id,
                            "error": str(e)
                        })
            except Exception as e:
                logger.error(f"Failed to sync repository {repo_id}: {e}")
                results["errors"] += 1
                results["details"].append({
                    "repo": repo_id,
                    "error": str(e)
                })
    except Exception as e:
        logger.error(f"Bug sync failed: {e}")
        results["errors"] += 1
        results["details"].append({
            "error": str(e)
        })
    
    # Log results
    logger.info(f"Bug sync completed: {results['synced']} synced, {results['errors']} errors")
    return results

async def schedule_bug_sync(interval: int = 3600) -> None:
    """Schedule periodic bug synchronization
    
    Args:
        interval: Sync interval in seconds (default: 1 hour)
    """
    while True:
        try:
            await sync_bugs()
        except Exception as e:
            logger.error(f"Scheduled bug sync failed: {e}")
        
        await asyncio.sleep(interval)

# Export key components
__all__ = [
    'sync_bugs',
    'schedule_bug_sync'
] 