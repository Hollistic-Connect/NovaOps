"""
NovaOps Autonomous Decision-Making Agent

This module implements the core autonomous decision-making capabilities
with full knowledge base integration and learning from MystiConnect data.
"""

import os
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
import asyncio

from .llm import LLMManager
from .memory import Memory as MemoryManager

logger = logging.getLogger('novaops.autonomous')

class AutonomousAgent:
    """Main autonomous decision-making agent for MystiConnect"""
    
    def __init__(self, openai_api_key: str = None):
        """Initialize the autonomous agent
        
        Args:
            openai_api_key: OpenAI API key for GPT-4 access
        """
        # Initialize LLM with API key
        self.llm = LLMManager(api_key=openai_api_key, model="gpt-4")
        
        # Initialize memory
        self.memory = MemoryManager(str(Path(__file__).parent.parent / "memory"))
        
        # Initialize knowledge base
        self.knowledge = KnowledgeBase()
        
        # Load MystiConnect identity and rules
        self.identity = self._load_identity()
        self.rules = self._load_rules()
        
        # Decision history for learning
        self.decision_history = []
        
        logger.info("Autonomous agent initialized")
    
    def _load_identity(self) -> Dict[str, Any]:
        """Load NovaOps identity from knowledge base"""
        identity_path = Path(__file__).parent.parent.parent / "knowledge" / "00_manifest" / "novaops_identity.md"
        if identity_path.exists():
            with open(identity_path, 'r', encoding='utf-8') as f:
                content = f.read()
                return {
                    "name": "NovaOps",
                    "role": "Autonomous AI Agent for MystiConnect",
                    "personality": content,
                    "brand": "MystiConnect"
                }
        return {"name": "NovaOps", "role": "AI Assistant"}
    
    def _load_rules(self) -> List[str]:
        """Load fail-safe rules from knowledge base"""
        rules_path = Path(__file__).parent.parent.parent / "knowledge" / "00_manifest" / "fail_safe_rules.md"
        rules = []
        if rules_path.exists():
            with open(rules_path, 'r', encoding='utf-8') as f:
                rules = f.read().split('\n')
        return rules
    
    async def make_decision(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Make an autonomous decision based on context
        
        Args:
            context: Current situation requiring a decision
            
        Returns:
            Decision with action plan and reasoning
        """
        # Gather relevant knowledge
        relevant_knowledge = await self.knowledge.search(context.get('query', ''))
        
        # Get recent memory context
        recent_decisions = self.memory.get_recent_items('decisions', limit=5)
        
        # Build decision prompt
        prompt = self._build_decision_prompt(context, relevant_knowledge, recent_decisions)
        
        # Get decision from GPT-4
        system_prompt = f"""You are {self.identity['name']}, {self.identity['role']}.
        
Your personality: {self.identity.get('personality', 'Professional and helpful')}

You must follow these rules:
{chr(10).join(self.rules)}

Make decisions that align with MystiConnect's goals and brand values.
Always provide clear reasoning and actionable steps."""

        response = self.llm.complete(prompt, system_prompt, max_tokens=1000)
        
        # Parse and structure the decision
        decision = self._parse_decision(response, context)
        
        # Store decision in memory for learning
        self.memory.store_item('decisions', decision)
        self.decision_history.append(decision)
        
        # Log the decision
        logger.info(f"Autonomous decision made: {decision['action']}")
        
        return decision
    
    def _build_decision_prompt(self, context: Dict, knowledge: List[Dict], history: List[Dict]) -> str:
        """Build a comprehensive prompt for decision making"""
        prompt = f"""Current Situation:
{json.dumps(context, indent=2)}

Relevant Knowledge:
{self._format_knowledge(knowledge)}

Recent Decision History:
{self._format_history(history)}

Based on this information, what decision should be made? Provide:
1. Recommended action
2. Reasoning
3. Expected outcome
4. Risk assessment
5. Alternative options

Format your response as JSON."""
        
        return prompt
    
    def _format_knowledge(self, knowledge: List[Dict]) -> str:
        """Format knowledge items for the prompt"""
        if not knowledge:
            return "No specific knowledge found."
        
        formatted = []
        for item in knowledge[:5]:  # Top 5 most relevant
            formatted.append(f"- {item.get('title', 'Unknown')}: {item.get('content', '')[:200]}...")
        
        return "\n".join(formatted)
    
    def _format_history(self, history: List[Dict]) -> str:
        """Format decision history for context"""
        if not history:
            return "No recent decisions."
        
        formatted = []
        for decision in history:
            formatted.append(f"- {decision.get('timestamp', 'Unknown time')}: {decision.get('action', 'Unknown action')} (Outcome: {decision.get('outcome', 'Pending')})")
        
        return "\n".join(formatted)
    
    def _parse_decision(self, response: str, context: Dict) -> Dict[str, Any]:
        """Parse LLM response into structured decision"""
        try:
            # Try to parse as JSON
            decision_data = json.loads(response)
        except:
            # Fallback to text parsing
            decision_data = {
                "action": response.split('\n')[0] if response else "No action",
                "reasoning": response,
                "expected_outcome": "Unknown",
                "risk_assessment": "Medium",
                "alternatives": []
            }
        
        # Add metadata
        decision = {
            "id": self.memory.generate_id(),
            "timestamp": datetime.now().isoformat(),
            "context": context,
            "decision": decision_data,
            "status": "pending",
            "outcome": None
        }
        
        return decision
    
    async def learn_from_outcome(self, decision_id: str, outcome: Dict[str, Any]):
        """Learn from the outcome of a decision
        
        Args:
            decision_id: ID of the decision
            outcome: Actual outcome data
        """
        # Find the decision
        decision = next((d for d in self.decision_history if d['id'] == decision_id), None)
        if not decision:
            logger.warning(f"Decision {decision_id} not found for learning")
            return
        
        # Update decision with outcome
        decision['outcome'] = outcome
        decision['status'] = 'completed'
        
        # Analyze success/failure
        success = outcome.get('success', False)
        
        # Generate learning prompt
        learning_prompt = f"""Decision Analysis:
Original Decision: {json.dumps(decision['decision'], indent=2)}
Actual Outcome: {json.dumps(outcome, indent=2)}
Success: {success}

What can be learned from this outcome? How should future similar decisions be adjusted?"""

        # Get learning insights
        insights = self.llm.complete(learning_prompt, max_tokens=500)
        
        # Store learning in knowledge base
        self.knowledge.add_learning({
            "decision_id": decision_id,
            "insights": insights,
            "success": success,
            "timestamp": datetime.now().isoformat()
        })
        
        logger.info(f"Learned from decision {decision_id}: Success={success}")
    
    async def autonomous_loop(self):
        """Main autonomous operation loop"""
        logger.info("Starting autonomous operation loop")
        
        while True:
            try:
                # Check for pending tasks
                pending_tasks = await self._get_pending_tasks()
                
                for task in pending_tasks:
                    # Make decision about the task
                    decision = await self.make_decision({
                        "type": "task",
                        "task": task,
                        "query": f"How should I handle task: {task.get('description', 'Unknown task')}"
                    })
                    
                    # Execute the decision
                    await self._execute_decision(decision)
                
                # Check for system alerts
                alerts = await self._check_system_alerts()
                for alert in alerts:
                    decision = await self.make_decision({
                        "type": "alert",
                        "alert": alert,
                        "query": f"System alert: {alert.get('message', 'Unknown alert')}"
                    })
                    
                    await self._execute_decision(decision)
                
                # Sleep before next iteration
                await asyncio.sleep(60)  # Check every minute
                
            except Exception as e:
                logger.error(f"Error in autonomous loop: {e}")
                await asyncio.sleep(300)  # Wait 5 minutes on error
    
    async def _get_pending_tasks(self) -> List[Dict]:
        """Get pending tasks that need decisions"""
        # This would connect to the task management system
        return self.memory.get_items_by_status('tasks', 'pending')
    
    async def _check_system_alerts(self) -> List[Dict]:
        """Check for system alerts requiring attention"""
        # This would connect to monitoring systems
        return []
    
    async def _execute_decision(self, decision: Dict):
        """Execute a decision"""
        action = decision['decision'].get('action', '')
        
        logger.info(f"Executing decision: {action}")
        
        # Here you would implement actual execution logic
        # For now, just log it
        outcome = {
            "success": True,
            "message": f"Executed: {action}",
            "timestamp": datetime.now().isoformat()
        }
        
        # Learn from the outcome
        await self.learn_from_outcome(decision['id'], outcome)


class KnowledgeBase:
    """Knowledge base manager for MystiConnect data"""
    
    def __init__(self):
        self.knowledge_path = Path(__file__).parent.parent.parent / "knowledge"
        self.indexed_knowledge = []
        self.learnings = []
        self._index_knowledge()
    
    def _index_knowledge(self):
        """Index all knowledge base files"""
        for root, dirs, files in os.walk(self.knowledge_path):
            for file in files:
                if file.endswith('.md'):
                    file_path = Path(root) / file
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            content = f.read()
                            self.indexed_knowledge.append({
                                "file": str(file_path),
                                "title": file.replace('.md', '').replace('_', ' ').title(),
                                "content": content,
                                "category": Path(root).name
                            })
                    except Exception as e:
                        logger.error(f"Error indexing {file_path}: {e}")
        
        logger.info(f"Indexed {len(self.indexed_knowledge)} knowledge files")
    
    async def search(self, query: str) -> List[Dict]:
        """Search knowledge base for relevant information"""
        # Simple keyword search for now
        # In production, this would use embeddings and vector search
        results = []
        query_lower = query.lower()
        
        for item in self.indexed_knowledge:
            if query_lower in item['content'].lower() or query_lower in item['title'].lower():
                results.append(item)
        
        # Sort by relevance (simple length-based for now)
        results.sort(key=lambda x: len(x['content']))
        
        return results[:10]  # Top 10 results
    
    def add_learning(self, learning: Dict):
        """Add a new learning from decision outcomes"""
        self.learnings.append(learning)
        
        # Save to file
        learnings_file = self.knowledge_path / "learnings.json"
        with open(learnings_file, 'w') as f:
            json.dump(self.learnings, f, indent=2) 