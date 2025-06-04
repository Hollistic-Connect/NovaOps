"""
NovaOps AI Connector
Interfaces with the NovaOps AI system from Discord commands
"""

import os
import sys
import logging
import aiohttp
import json
from pathlib import Path
from typing import Dict, Any, Optional

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

logger = logging.getLogger('novaops.discord.ai_connector')

class NovaOpsAI:
    """Interface to NovaOps AI system with Mistral 7B"""
    
    def __init__(self):
        """Initialize the AI connector"""
        self.brain = None
        self.task_manager = None
        self.agents = {}
        
        # Mistral configuration
        self.mistral_api_url = os.getenv("MISTRAL_API_URL", "http://localhost:11434/api/generate")
        self.mistral_model = os.getenv("MISTRAL_MODEL", "mistral:7b")
        
        self._initialize_novaops()
    
    def _initialize_novaops(self):
        """Initialize connections to NovaOps components"""
        try:
            # Import NovaOps core components
            from core import brain
            self.brain = brain
            logger.info("✅ Connected to NovaOps Brain")
            
            # Import task manager
            try:
                from core.task_manager import TaskManager
                self.task_manager = TaskManager()
                logger.info("✅ Connected to Task Manager")
            except ImportError:
                from agents.task_master import get_agent
                self.task_manager = get_agent()
                logger.info("✅ Connected to Task Master")
            
            # Import agents
            try:
                from agents import ai_monitor, app_health, bug_tracker
                self.agents = {
                    'ai_monitor': ai_monitor.get_agent(),
                    'app_health': app_health.get_agent(),
                    'bug_tracker': bug_tracker.get_agent()
                }
                logger.info(f"✅ Connected to {len(self.agents)} agents")
            except ImportError as e:
                logger.warning(f"⚠️ Could not import some agents: {e}")
                
        except Exception as e:
            logger.error(f"❌ Failed to initialize NovaOps connections: {e}")
    
    async def ask_question(self, question: str, user_context: Dict[str, Any] = None) -> str:
        """Ask NovaOps AI a question using Mistral 7B
        
        Args:
            question: User's question
            user_context: Context about the user and conversation
            
        Returns:
            AI response
        """
        try:
            # Try NovaOps brain first if available
            if self.brain:
                try:
                    context = {
                        "source": "discord",
                        "user": user_context.get("username", "unknown") if user_context else "unknown",
                        "channel": user_context.get("channel", "unknown") if user_context else "unknown"
                    }
                    
                    response = self.brain.process(question, context)
                    
                    if isinstance(response, dict):
                        return response.get("response", "🤔 I processed your request but got an unexpected response format.")
                    
                    return str(response)
                except Exception as e:
                    logger.warning(f"NovaOps brain error, falling back to Mistral: {e}")
            
            # Fallback to Mistral 7B
            return await self._ask_mistral(question, user_context)
            
        except Exception as e:
            logger.error(f"Error processing question: {e}")
            return f"❌ Error processing your question: {str(e)[:100]}..."
    
    async def _ask_mistral(self, question: str, user_context: Dict[str, Any] = None) -> str:
        """Ask Mistral 7B directly
        
        Args:
            question: User's question
            user_context: Context about the user and conversation
            
        Returns:
            Mistral response
        """
        try:
            # Prepare context for Mistral
            context_str = ""
            if user_context:
                username = user_context.get("username", "User")
                channel = user_context.get("channel", "Discord")
                context_str = f"\nContext: {username} is asking in {channel} channel."
            
            # Create prompt for Mistral
            prompt = f"""You are NovaOps AI, a helpful assistant for project management and operations. You help with tasks, questions, and provide insights.

{context_str}

User Question: {question}

Please provide a helpful, concise response:"""

            # Prepare request payload for Ollama API
            payload = {
                "model": self.mistral_model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.7,
                    "max_tokens": 1000
                }
            }
            
            # Make request to Mistral
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    self.mistral_api_url,
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    if response.status == 200:
                        result = await response.json()
                        mistral_response = result.get("response", "").strip()
                        
                        if mistral_response:
                            return mistral_response
                        else:
                            return "🤔 I received your question but got an empty response. Please try again."
                    else:
                        error_text = await response.text()
                        logger.error(f"Mistral API error {response.status}: {error_text}")
                        return f"❌ AI service temporarily unavailable (Error {response.status}). Please try again later."
        
        except aiohttp.ClientError as e:
            logger.error(f"Network error connecting to Mistral: {e}")
            return "❌ Cannot connect to AI service. Please check if Mistral is running on localhost:11434"
        except Exception as e:
            logger.error(f"Error with Mistral request: {e}")
            return f"❌ AI service error: {str(e)[:100]}..."
    
    async def create_task(self, description: str, user_id: str, priority: str = "medium") -> Dict[str, Any]:
        """Create a new task
        
        Args:
            description: Task description
            user_id: User who created the task
            priority: Task priority
            
        Returns:
            Task creation result
        """
        try:
            if not self.task_manager:
                return {"success": False, "message": "Task manager not available"}
            
            # Create task through task manager
            task_data = {
                "description": description,
                "creator": user_id,
                "priority": priority,
                "source": "discord"
            }
            
            result = self.task_manager.process(f"create {description}", task_data)
            
            return {
                "success": True,
                "task_id": result.get("task_id", "unknown"),
                "message": f"✅ Task created: {description}"
            }
            
        except Exception as e:
            logger.error(f"Error creating task: {e}")
            return {
                "success": False,
                "message": f"❌ Failed to create task: {str(e)[:100]}..."
            }
    
    async def get_system_status(self) -> Dict[str, Any]:
        """Get NovaOps system status
        
        Returns:
            System status information
        """
        try:
            status = {"timestamp": str(Path().resolve()), "components": {}}
            
            # Check brain status
            if self.brain:
                try:
                    brain_status = self.brain.get_status()
                    status["components"]["brain"] = {
                        "status": "operational",
                        "details": brain_status
                    }
                except Exception as e:
                    status["components"]["brain"] = {
                        "status": "error",
                        "error": str(e)
                    }
            else:
                status["components"]["brain"] = {"status": "unavailable"}
            
            # Check Mistral status
            try:
                await self._check_mistral_status()
                status["components"]["mistral"] = {
                    "status": "operational",
                    "details": f"Model: {self.mistral_model}, URL: {self.mistral_api_url}"
                }
            except Exception as e:
                status["components"]["mistral"] = {
                    "status": "error",
                    "error": str(e)
                }
            
            # Check agents
            for agent_name, agent in self.agents.items():
                try:
                    agent_status = agent.get_status()
                    status["components"][agent_name] = {
                        "status": "operational",
                        "details": agent_status
                    }
                except Exception as e:
                    status["components"][agent_name] = {
                        "status": "error", 
                        "error": str(e)
                    }
            
            return status
            
        except Exception as e:
            logger.error(f"Error getting system status: {e}")
            return {
                "timestamp": str(Path().resolve()),
                "error": str(e),
                "components": {}
            }
    
    async def _check_mistral_status(self):
        """Check if Mistral is available"""
        async with aiohttp.ClientSession() as session:
            async with session.post(
                self.mistral_api_url,
                json={
                    "model": self.mistral_model,
                    "prompt": "test",
                    "stream": False
                },
                timeout=aiohttp.ClientTimeout(total=5)
            ) as response:
                if response.status != 200:
                    raise Exception(f"Mistral API returned status {response.status}")
    
    async def assign_task(self, task_id: str, assignee: str) -> Dict[str, Any]:
        """Assign a task to someone
        
        Args:
            task_id: Task ID
            assignee: Person to assign to
            
        Returns:
            Assignment result
        """
        try:
            if not self.task_manager:
                return {"success": False, "message": "Task manager not available"}
            
            result = self.task_manager.process(f"assign {task_id} to {assignee}")
            
            return {
                "success": True,
                "message": f"✅ Task {task_id} assigned to {assignee}"
            }
            
        except Exception as e:
            logger.error(f"Error assigning task: {e}")
            return {
                "success": False,
                "message": f"❌ Failed to assign task: {str(e)[:100]}..."
            }
    
    async def log_insight(self, insight: str, user_id: str) -> Dict[str, Any]:
        """Log an insight to the knowledge base
        
        Args:
            insight: The insight to log
            user_id: User who provided the insight
            
        Returns:
            Logging result
        """
        try:
            # Try to save to knowledge base
            from datetime import datetime
            
            insight_data = {
                "timestamp": datetime.now().isoformat(),
                "user": user_id,
                "content": insight,
                "source": "discord"
            }
            
            # Save to knowledge base (if available)
            try:
                from core.knowledge_manager import KnowledgeManager
                km = KnowledgeManager()
                km.add_insight(insight_data)
            except ImportError:
                # Fallback: save to file
                logs_dir = Path("logs")
                insights_file = logs_dir / "insights.jsonl"
                
                import json
                with open(insights_file, 'a', encoding='utf-8') as f:
                    f.write(json.dumps(insight_data) + '\n')
            
            return {
                "success": True,
                "message": f"✅ Insight logged: {insight[:50]}..."
            }
            
        except Exception as e:
            logger.error(f"Error logging insight: {e}")
            return {
                "success": False,
                "message": f"❌ Failed to log insight: {str(e)[:100]}..."
            }

# Global instance
_ai_connector = NovaOpsAI()

def get_ai_connector() -> NovaOpsAI:
    """Get the global AI connector instance"""
    return _ai_connector 