"""
Agent Communication System for NovaOps

Enables agents to communicate with each other, share context,
and coordinate actions.
"""

import json
import logging
from typing import Dict, Any, List, Optional, Callable
from datetime import datetime
from pathlib import Path
from queue import Queue
import threading

logger = logging.getLogger('novaops.core.communication')

class AgentMessage:
    """Represents a message between agents"""
    
    def __init__(self, sender: str, recipient: str, message_type: str, 
                 content: Any, priority: int = 5):
        self.id = f"{sender}_{recipient}_{datetime.now().timestamp()}"
        self.sender = sender
        self.recipient = recipient
        self.message_type = message_type
        self.content = content
        self.priority = priority
        self.timestamp = datetime.now()
        self.status = "pending"
        self.response = None

class CommunicationHub:
    """Central hub for agent communication"""
    
    def __init__(self):
        self.agents = {}
        self.message_queue = Queue()
        self.message_history = []
        self.shared_context = {}
        self.subscriptions = {}  # Agent subscriptions to events
        self.running = False
        self.processor_thread = None
        
        # Load communication history
        self.history_file = Path("memory/agent_communications.json")
        self._load_history()
        
        logger.info("Communication Hub initialized")
    
    def _load_history(self):
        """Load communication history"""
        if self.history_file.exists():
            with open(self.history_file, 'r') as f:
                data = json.load(f)
                # Convert back to AgentMessage objects
                for msg_data in data:
                    msg = AgentMessage(
                        msg_data["sender"],
                        msg_data["recipient"],
                        msg_data["message_type"],
                        msg_data["content"],
                        msg_data.get("priority", 5)
                    )
                    msg.status = msg_data.get("status", "completed")
                    msg.response = msg_data.get("response")
                    self.message_history.append(msg)
    
    def _save_history(self):
        """Save communication history"""
        # Convert to serializable format
        history_data = []
        for msg in self.message_history[-1000:]:  # Keep last 1000 messages
            history_data.append({
                "sender": msg.sender,
                "recipient": msg.recipient,
                "message_type": msg.message_type,
                "content": msg.content,
                "priority": msg.priority,
                "timestamp": msg.timestamp.isoformat(),
                "status": msg.status,
                "response": msg.response
            })
        
        self.history_file.parent.mkdir(exist_ok=True)
        with open(self.history_file, 'w') as f:
            json.dump(history_data, f, indent=2)
    
    def register_agent(self, agent_name: str, agent_instance: Any):
        """Register an agent with the communication hub"""
        self.agents[agent_name] = agent_instance
        self.subscriptions[agent_name] = []
        logger.info(f"Registered agent: {agent_name}")
    
    def subscribe(self, agent_name: str, event_type: str):
        """Subscribe an agent to specific event types"""
        if agent_name in self.subscriptions:
            self.subscriptions[agent_name].append(event_type)
            logger.debug(f"{agent_name} subscribed to {event_type}")
    
    def send_message(self, sender: str, recipient: str, message_type: str, 
                    content: Any, priority: int = 5) -> str:
        """Send a message from one agent to another"""
        message = AgentMessage(sender, recipient, message_type, content, priority)
        self.message_queue.put(message)
        
        # If not running, process immediately
        if not self.running:
            self._process_message(message)
        
        return message.id
    
    def broadcast(self, sender: str, event_type: str, content: Any):
        """Broadcast an event to all subscribed agents"""
        for agent_name, subscriptions in self.subscriptions.items():
            if event_type in subscriptions and agent_name != sender:
                self.send_message(sender, agent_name, event_type, content)
    
    def _process_message(self, message: AgentMessage):
        """Process a single message"""
        try:
            # Check if recipient exists
            if message.recipient not in self.agents:
                message.status = "failed"
                message.response = {"error": f"Agent {message.recipient} not found"}
                return
            
            recipient_agent = self.agents[message.recipient]
            
            # Check if agent has process_message method
            if hasattr(recipient_agent, "process_message"):
                response = recipient_agent.process_message(
                    message.sender,
                    message.message_type,
                    message.content
                )
            else:
                # Fallback to general process method
                context = {
                    "sender": message.sender,
                    "message_type": message.message_type,
                    "content": message.content
                }
                response = recipient_agent.process(f"message from {message.sender}", context)
            
            message.status = "completed"
            message.response = response
            
        except Exception as e:
            logger.error(f"Error processing message: {e}")
            message.status = "error"
            message.response = {"error": str(e)}
        
        finally:
            self.message_history.append(message)
            if len(self.message_history) % 10 == 0:  # Save every 10 messages
                self._save_history()
    
    def start(self):
        """Start the message processing thread"""
        if not self.running:
            self.running = True
            self.processor_thread = threading.Thread(target=self._process_queue)
            self.processor_thread.daemon = True
            self.processor_thread.start()
            logger.info("Communication Hub started")
    
    def stop(self):
        """Stop the message processing thread"""
        self.running = False
        if self.processor_thread:
            self.processor_thread.join()
        self._save_history()
        logger.info("Communication Hub stopped")
    
    def _process_queue(self):
        """Process messages from the queue"""
        while self.running:
            try:
                message = self.message_queue.get(timeout=1)
                self._process_message(message)
            except:
                continue  # Timeout or error
    
    def update_shared_context(self, key: str, value: Any, agent_name: str):
        """Update shared context that all agents can access"""
        self.shared_context[key] = {
            "value": value,
            "updated_by": agent_name,
            "timestamp": datetime.now().isoformat()
        }
        
        # Notify interested agents
        self.broadcast(agent_name, "context_update", {"key": key, "value": value})
    
    def get_shared_context(self, key: str = None) -> Any:
        """Get shared context"""
        if key:
            return self.shared_context.get(key, {}).get("value")
        return self.shared_context
    
    def get_agent_conversations(self, agent1: str, agent2: str) -> List[Dict]:
        """Get conversation history between two agents"""
        conversations = []
        for msg in self.message_history:
            if (msg.sender == agent1 and msg.recipient == agent2) or \
               (msg.sender == agent2 and msg.recipient == agent1):
                conversations.append({
                    "sender": msg.sender,
                    "recipient": msg.recipient,
                    "type": msg.message_type,
                    "content": msg.content,
                    "response": msg.response,
                    "timestamp": msg.timestamp.isoformat()
                })
        return conversations
    
    def get_communication_stats(self) -> Dict[str, Any]:
        """Get communication statistics"""
        stats = {
            "total_messages": len(self.message_history),
            "agents_registered": len(self.agents),
            "message_types": {},
            "agent_activity": {},
            "error_rate": 0
        }
        
        error_count = 0
        for msg in self.message_history:
            # Count message types
            if msg.message_type not in stats["message_types"]:
                stats["message_types"][msg.message_type] = 0
            stats["message_types"][msg.message_type] += 1
            
            # Count agent activity
            if msg.sender not in stats["agent_activity"]:
                stats["agent_activity"][msg.sender] = {"sent": 0, "received": 0}
            if msg.recipient not in stats["agent_activity"]:
                stats["agent_activity"][msg.recipient] = {"sent": 0, "received": 0}
            
            stats["agent_activity"][msg.sender]["sent"] += 1
            stats["agent_activity"][msg.recipient]["received"] += 1
            
            # Count errors
            if msg.status == "error":
                error_count += 1
        
        stats["error_rate"] = (error_count / len(self.message_history) * 100) if self.message_history else 0
        
        return stats

# Global communication hub instance
comm_hub = CommunicationHub()

# Helper functions for agents to use
def send_to_agent(sender: str, recipient: str, message: str, data: Any = None) -> str:
    """Send a message to another agent"""
    return comm_hub.send_message(sender, recipient, message, data)

def broadcast_event(sender: str, event: str, data: Any = None):
    """Broadcast an event to subscribed agents"""
    comm_hub.broadcast(sender, event, data)

def share_context(key: str, value: Any, agent_name: str):
    """Share context with other agents"""
    comm_hub.update_shared_context(key, value, agent_name)

def get_context(key: str = None) -> Any:
    """Get shared context"""
    return comm_hub.get_shared_context(key) 