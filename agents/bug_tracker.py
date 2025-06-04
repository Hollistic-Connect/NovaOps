"""
NovaOps Bug Tracker Agent

This agent monitors and manages bugs/issues:
- Syncs with GitHub issues
- Parses error logs
- Tracks bug status and priorities
- Provides summaries and reports
"""

import os
import json
import logging
import requests
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta

# Configure logging
logger = logging.getLogger('novaops.agents.bug_tracker')

class Agent:
    """Bug Tracker Agent for NovaOps"""
    
    def __init__(self):
        """Initialize the Bug Tracker agent"""
        self.name = "bug_tracker"
        self.github_token = os.environ.get("GITHUB_TOKEN")
        self.github_repos = []
        self.issues_cache = {}
        self.last_sync = None
        self.error_logs = []
        
        # Load repositories from environment or settings
        self._load_repos()
        
        logger.info(f"Bug Tracker agent initialized with {len(self.github_repos)} repositories")
    
    def _load_repos(self):
        """Load repositories to monitor from environment or settings"""
        # Default repos (should be loaded from config)
        default_repos = [
            {
                "owner": "example",
                "name": "mysticonnect",
                "issues_enabled": True
            }
        ]
        
        # Try to load from environment or config
        # For now, use default repos
        self.github_repos = default_repos
    
    def process(self, command: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Process a command related to bug tracking
        
        Args:
            command: Command string to process
            context: Additional context
            
        Returns:
            Response data
        """
        command = command.lower().strip()
        
        if "sync" in command:
            return self.sync_bugs()
            
        if "list" in command or "show" in command:
            return self.list_bugs()
            
        if "report" in command or "summary" in command:
            return self.generate_report()
            
        # Default action is to list bugs
        return self.list_bugs()
    
    def sync_bugs(self) -> Dict[str, Any]:
        """Sync bugs from GitHub
        
        Returns:
            Status of sync operation
        """
        result = {
            "timestamp": str(datetime.now()),
            "repositories": {},
            "total_issues": 0,
            "new_issues": 0,
            "updated_issues": 0
        }
        
        # Skip if no GitHub token
        if not self.github_token:
            result["error"] = "GitHub token not available"
            logger.warning("Cannot sync bugs: GitHub token not available")
            return result
        
        # For each repo, fetch issues
        for repo in self.github_repos:
            repo_id = f"{repo['owner']}/{repo['name']}"
            
            try:
                issues = self._fetch_github_issues(repo['owner'], repo['name'])
                
                # Count new and updated issues
                old_issues = self.issues_cache.get(repo_id, {})
                new_count = 0
                updated_count = 0
                
                for issue in issues:
                    issue_id = str(issue["number"])
                    if issue_id not in old_issues:
                        new_count += 1
                    elif old_issues[issue_id]["updated_at"] != issue["updated_at"]:
                        updated_count += 1
                
                # Update cache
                issue_dict = {str(issue["number"]): issue for issue in issues}
                self.issues_cache[repo_id] = issue_dict
                
                # Update result
                result["repositories"][repo_id] = {
                    "total_issues": len(issues),
                    "new_issues": new_count,
                    "updated_issues": updated_count
                }
                
                result["total_issues"] += len(issues)
                result["new_issues"] += new_count
                result["updated_issues"] += updated_count
                
            except Exception as e:
                logger.error(f"Error syncing issues for {repo_id}: {str(e)}")
                result["repositories"][repo_id] = {
                    "error": str(e)
                }
        
        self.last_sync = datetime.now()
        return result
    
    def _fetch_github_issues(self, owner: str, repo: str) -> List[Dict[str, Any]]:
        """Fetch issues from GitHub for a repository
        
        Args:
            owner: Repository owner
            repo: Repository name
            
        Returns:
            List of issues
        """
        url = f"https://api.github.com/repos/{owner}/{repo}/issues"
        headers = {
            "Accept": "application/vnd.github.v3+json"
        }
        
        if self.github_token:
            headers["Authorization"] = f"token {self.github_token}"
        
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        
        return response.json()
    
    def list_bugs(self) -> Dict[str, Any]:
        """List bugs/issues
        
        Returns:
            List of bugs/issues
        """
        # If never synced or synced more than 1 hour ago, sync first
        if not self.last_sync or (datetime.now() - self.last_sync) > timedelta(hours=1):
            self.sync_bugs()
        
        result = {
            "timestamp": str(datetime.now()),
            "repositories": {},
            "total_issues": 0,
            "open_issues": 0,
            "closed_issues": 0
        }
        
        # Compile issues from cache
        for repo_id, issues in self.issues_cache.items():
            open_issues = []
            closed_issues = []
            
            for issue_id, issue in issues.items():
                issue_summary = {
                    "id": issue_id,
                    "title": issue["title"],
                    "url": issue["html_url"],
                    "state": issue["state"],
                    "created_at": issue["created_at"],
                    "updated_at": issue["updated_at"],
                    "labels": [label["name"] for label in issue.get("labels", [])]
                }
                
                if issue["state"] == "open":
                    open_issues.append(issue_summary)
                else:
                    closed_issues.append(issue_summary)
            
            result["repositories"][repo_id] = {
                "open_issues": open_issues,
                "closed_issues": closed_issues
            }
            
            result["total_issues"] += len(open_issues) + len(closed_issues)
            result["open_issues"] += len(open_issues)
            result["closed_issues"] += len(closed_issues)
        
        return result
    
    def generate_report(self) -> Dict[str, Any]:
        """Generate a bug report
        
        Returns:
            Bug report data
        """
        # Make sure we have latest data
        if not self.last_sync or (datetime.now() - self.last_sync) > timedelta(hours=1):
            self.sync_bugs()
        
        # Similar to list_bugs but with more analysis
        result = {
            "timestamp": str(datetime.now()),
            "report_type": "bug_summary",
            "summary": {
                "total_repositories": len(self.github_repos),
                "total_issues": 0,
                "open_issues": 0,
                "closed_issues": 0,
                "recently_updated": 0,
                "oldest_open_issue": None,
                "most_active_repo": None
            },
            "repositories": {}
        }
        
        # Track most updated repo
        most_updated_count = 0
        most_updated_repo = None
        
        # Analyze issues
        for repo_id, issues in self.issues_cache.items():
            open_count = 0
            closed_count = 0
            recent_updates = 0
            oldest_timestamp = None
            
            for issue_id, issue in issues.items():
                if issue["state"] == "open":
                    open_count += 1
                    
                    # Check if oldest
                    created_at = datetime.fromisoformat(issue["created_at"].replace("Z", "+00:00"))
                    if not oldest_timestamp or created_at < oldest_timestamp:
                        oldest_timestamp = created_at
                        result["summary"]["oldest_open_issue"] = {
                            "repo": repo_id,
                            "issue_id": issue_id,
                            "title": issue["title"],
                            "created_at": issue["created_at"]
                        }
                else:
                    closed_count += 1
                
                # Check if recently updated (last 7 days)
                updated_at = datetime.fromisoformat(issue["updated_at"].replace("Z", "+00:00"))
                if (datetime.now().astimezone() - updated_at) < timedelta(days=7):
                    recent_updates += 1
            
            # Update repo stats
            result["repositories"][repo_id] = {
                "open_issues": open_count,
                "closed_issues": closed_count,
                "recent_updates": recent_updates
            }
            
            # Update summary
            result["summary"]["total_issues"] += open_count + closed_count
            result["summary"]["open_issues"] += open_count
            result["summary"]["closed_issues"] += closed_count
            result["summary"]["recently_updated"] += recent_updates
            
            # Check if most active
            if recent_updates > most_updated_count:
                most_updated_count = recent_updates
                most_updated_repo = repo_id
        
        result["summary"]["most_active_repo"] = most_updated_repo
        
        return result
    
    def get_status(self) -> Dict[str, Any]:
        """Get the current status of the agent
        
        Returns:
            Agent status data
        """
        return {
            "name": self.name,
            "type": "bug_tracker",
            "repositories_monitored": len(self.github_repos),
            "github_configured": self.github_token is not None,
            "last_sync": str(self.last_sync) if self.last_sync else None,
            "issues_tracked": sum(len(issues) for issues in self.issues_cache.values())
        }
    
    def get_tools(self) -> Dict[str, callable]:
        """Get tools provided by this agent
        
        Returns:
            Dictionary of tool name to function
        """
        return {
            "sync_bugs": self.sync_bugs,
            "list_bugs": self.list_bugs,
            "generate_report": self.generate_report
        }


# Create global instance
_agent = Agent()

def sync_bugs() -> Dict[str, Any]:
    """Sync bugs from GitHub using the global agent"""
    return _agent.sync_bugs()

def list_bugs() -> Dict[str, Any]:
    """List bugs using the global agent"""
    return _agent.list_bugs()

def generate_report() -> Dict[str, Any]:
    """Generate a bug report using the global agent"""
    return _agent.generate_report()

def get_agent() -> Agent:
    """Get the global agent instance"""
    return _agent 