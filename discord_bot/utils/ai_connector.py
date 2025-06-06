"""
NovaOps Discord Bot AI Connector
Connects Discord bot to AI systems
"""

import asyncio
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime

from core.llm import get_llm_interface
from core.brain import get_novaops_brain
from core.memory import get_memory_system
from core.hallucination_manager import get_hallucination_manager

logger = logging.getLogger('novaops.discord.ai_connector')

class AIConnector:
    """Connects Discord interactions to NovaOps AI systems"""
    
    def __init__(self):
        """Initialize AI connector"""
        self.llm = get_llm_interface()
        self.brain = get_novaops_brain()
        self.memory = get_memory_system()
        self.hallucination_manager = get_hallucination_manager()
        logger.info("✅ AI Connector initialized")
    
    async def process_message(self, 
                            content: str, 
                            user_id: str,
                            username: str,
                            channel_id: str,
                            guild_id: Optional[str] = None) -> Dict[str, Any]:
        """Process a message through NovaOps AI"""
        try:
            # Create context for the message
            context = {
                'user_id': user_id,
                'username': username,
                'channel_id': channel_id,
                'guild_id': guild_id,
                'timestamp': datetime.now().isoformat()
            }
            
            # Check for hallucinations first
            hallucination_check = await self.hallucination_manager.check_content(
                content=content,
                context=context
            )
            
            if hallucination_check.detected:
                logger.warning(f"Hallucination detected in message from {username}: {hallucination_check.details}")
                return {
                    'success': False,
                    'message': "⚠️ Potential hallucination detected. Please rephrase your message.",
                    'details': hallucination_check.details
                }
            
            # Get relevant memory context
            memory_context = await self.memory.search_relevant(
                query=content,
                limit=5
            )
            
            # Generate response using LLM
            response = await self.llm.generate_with_fallback(
                prompt=content,
                context={
                    **context,
                    'memory': memory_context
                }
            )
            
            # Store interaction in memory
            await self.memory.store_interaction(
                user_id=user_id,
                content=content,
                response=response,
                context=context
            )
            
            return {
                'success': True,
                'message': response,
                'context': context
            }
            
        except Exception as e:
            logger.error(f"Error processing message: {e}")
            return {
                'success': False,
                'message': f"Error processing message: {str(e)}",
                'error': str(e)
            }
    
    async def create_task(self,
                         description: str,
                         user_id: str,
                         priority: str = "medium",
                         due_date: Optional[str] = None) -> Dict[str, Any]:
        """Create a task through NovaOps"""
        try:
            # Execute task creation command through brain
            result = await self.brain.execute_command('task.create', {
                'title': description[:50],  # First 50 chars as title
                'description': description,
                'priority': priority,
                'created_by': user_id,
                'due_date': due_date
            })
            
            if result['success']:
                return {
                    'success': True,
                    'task_id': result['result'].id,
                    'message': "Task created successfully"
                }
            else:
                return {
                    'success': False,
                    'message': result.get('error', 'Unknown error creating task')
                }
            
        except Exception as e:
            logger.error(f"Error creating task: {e}")
            return {
                'success': False,
                'message': f"Error creating task: {str(e)}"
            }
    
    async def assign_task(self,
                         task_id: str,
                         assignee: str) -> Dict[str, Any]:
        """Assign a task through NovaOps"""
        try:
            # Execute task assignment command through brain
            result = await self.brain.execute_command('task.update', {
                'task_id': task_id,
                'assigned_to': assignee
            })
            
            if result['success']:
                return {
                    'success': True,
                    'message': f"Task assigned to {assignee}"
                }
            else:
                return {
                    'success': False,
                    'message': result.get('error', 'Unknown error assigning task')
                }
            
        except Exception as e:
            logger.error(f"Error assigning task: {e}")
            return {
                'success': False,
                'message': f"Error assigning task: {str(e)}"
            }
    
    async def get_system_health(self) -> Dict[str, Any]:
        """Get NovaOps system health status"""
        try:
            # Get health status through brain
            result = await self.brain.execute_command('health.check')
            
            if result['success']:
                return {
                    'success': True,
                    'status': result['result']
                }
            else:
                return {
                    'success': False,
                    'message': result.get('error', 'Unknown error checking health')
                }
            
        except Exception as e:
            logger.error(f"Error getting system health: {e}")
            return {
                'success': False,
                'message': f"Error checking system health: {str(e)}"
            }
    
    async def get_analytics(self) -> Dict[str, Any]:
        """Get NovaOps analytics data"""
        try:
            # Get analytics through brain
            result = await self.brain.execute_command('analytics.summary')
            
            if result['success']:
                return {
                    'success': True,
                    'data': result['result']
                }
            else:
                return {
                    'success': False,
                    'message': result.get('error', 'Unknown error getting analytics')
                }
            
        except Exception as e:
            logger.error(f"Error getting analytics: {e}")
            return {
                'success': False,
                'message': f"Error getting analytics: {str(e)}"
            }

# Singleton instance
_connector_instance = None

def get_ai_connector() -> AIConnector:
    """Get or create AI connector instance"""
    global _connector_instance
    if _connector_instance is None:
        _connector_instance = AIConnector()
    return _connector_instance 