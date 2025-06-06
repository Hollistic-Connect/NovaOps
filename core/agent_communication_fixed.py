"""
Agent Communication System for NovaOps

Enables agents to communicate with each other, share context,
and coordinate actions.
"""

import json
import logging
import time
import os
import traceback
import tempfile
import uuid
import asyncio
from typing import Dict, Any, List, Optional, Callable, Tuple, Union, Set
from datetime import datetime
from pathlib import Path
from queue import Queue, Empty as QueueEmpty
import threading
from threading import RLock
import copy
from asyncio import Queue as AsyncQueue, QueueFull
from asyncio.exceptions import TimeoutError as AsyncTimeoutError
from contextlib import asynccontextmanager

# Configure module-level logging
logger = logging.getLogger('novaops.core.communication')

class AgentMessage:
    """Represents a message between agents"""
    
    def __init__(self, sender: str, recipient: str, message_type: str, 
                 content: Any, priority: int = 5, timeout: int = 30):
        """
        Initialize a new agent message
        
        Args:
            sender: Agent sending the message
            recipient: Intended recipient agent
            message_type: Type of message for routing and handling
            content: Message payload
            priority: Priority level (1-10, 10 being highest)
            timeout: Processing timeout in seconds
        """
        self.id = f"msg_{uuid.uuid4().hex[:10]}_{int(datetime.now().timestamp())}"
        self.sender = sender
        self.recipient = recipient
        self.message_type = message_type
        self.content = content
        self.priority = max(1, min(priority, 10))  # Limit within valid range
        self.timestamp = datetime.now()
        self.status = "pending"
        self.response = None
        self.timeout = timeout
        self.retry_count = 0
        self.max_retries = 3
        self.error = None
        self.processing_time = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert message to dictionary for serialization"""
        return {
            "id": self.id,
            "sender": self.sender,
            "recipient": self.recipient,
            "message_type": self.message_type,
            "content": self.content,
            "priority": self.priority,
            "timestamp": self.timestamp.isoformat(),
            "status": self.status,
            "response": self.response,
            "timeout": self.timeout,
            "retry_count": self.retry_count,
            "error": self.error,
            "processing_time": self.processing_time
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'AgentMessage':
        """Create message from dictionary representation"""
        try:
            msg = cls(
                sender=data["sender"],
                recipient=data["recipient"],
                message_type=data["message_type"],
                content=data["content"],
                priority=data.get("priority", 5),
                timeout=data.get("timeout", 30)
            )
            msg.id = data.get("id", msg.id)
            msg.timestamp = datetime.fromisoformat(data["timestamp"])
            msg.status = data.get("status", "pending")
            msg.response = data.get("response")
            msg.retry_count = data.get("retry_count", 0)
            msg.error = data.get("error")
            msg.processing_time = data.get("processing_time")
            return msg
        except (KeyError, ValueError) as e:
            logger.error(f"Error reconstructing message: {e}")
            raise ValueError(f"Invalid message data: {str(e)}")

class MessageSchema:
    """Defines message content schema for validation"""
    
    def __init__(self, message_type: str, 
                 required_fields: List[str] = None, 
                 field_types: Dict[str, type] = None,
                 allowed_values: Dict[str, List[Any]] = None):
        """
        Initialize a message schema
        
        Args:
            message_type: Type of message this schema applies to
            required_fields: List of field names that must be present
            field_types: Dictionary mapping field names to their expected types
            allowed_values: Dictionary mapping field names to list of allowed values
        """
        self.message_type = message_type
        self.required_fields = required_fields or []
        self.field_types = field_types or {}
        self.allowed_values = allowed_values or {}
    
    def validate(self, content: Any) -> Tuple[bool, str]:
        """
        Validate message content against schema
        
        Args:
            content: Message content to validate
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        # Must be a dictionary for structured validation
        if not isinstance(content, dict):
            return False, f"Content must be a dictionary for {self.message_type}"
        
        # Check required fields
        for field in self.required_fields:
            if field not in content:
                return False, f"Required field '{field}' missing"
        
        # Check field types
        for field, expected_type in self.field_types.items():
            if field in content and not isinstance(content[field], expected_type):
                return False, f"Field '{field}' must be of type {expected_type.__name__}"
        
        # Check allowed values
        for field, allowed in self.allowed_values.items():
            if field in content and content[field] not in allowed:
                return False, f"Field '{field}' must be one of: {', '.join(map(str, allowed))}"
        
        return True, "Valid"

class CommunicationHub:
    """Central hub for agent communication"""
    
    def __init__(self):
        """Initialize the communication hub"""
        self.agents = {}  # Registered agents
        self.message_queue = AsyncQueue(maxsize=1000)  # Bounded async queue
        self.queue_high_water_mark = 0.8  # 80% capacity triggers back-pressure
        self.queue_low_water_mark = 0.2   # 20% capacity releases back-pressure
        self.back_pressure_active = False
        self.back_pressure_lock = RLock()
        self.message_history = []  # History of processed messages
        self.shared_context = {}  # Context shared between agents
        self.subscriptions = {}  # Agent subscriptions to events
        self.running = False  # Flag for the processor thread
        self.processor_thread = None  # Thread for processing messages
        self.lock = RLock()  # Thread safety lock
        self.message_schemas = {}  # Message validation schemas
        self.event_hooks = {}  # Hooks for system events
        self.max_history = 5000  # Maximum history entries to keep
        self.processing_stats = {
            "processed": 0,
            "errors": 0,
            "timeouts": 0,
            "retries": 0,
            "avg_processing_time": 0
        }
        
        # Storage paths
        self.data_dir = Path("memory/communication")
        self.history_file = self.data_dir / "agent_communications.json"
        self.backup_dir = self.data_dir / "backups"
        
        # Initialize storage and load history
        self._init_storage()
        self._load_history()
        self._setup_default_schemas()
        
        logger.info("Communication Hub initialized")
    
    def _init_storage(self):
        """Initialize storage directories"""
        try:
            self.data_dir.mkdir(parents=True, exist_ok=True)
            self.backup_dir.mkdir(exist_ok=True)
        except Exception as e:
            logger.error(f"Failed to create storage directories: {e}")
            logger.error(traceback.format_exc())
    
    def _setup_default_schemas(self):
        """Setup default message schemas"""
        # Command schema
        self.register_message_schema(
            MessageSchema(
                "command",
                required_fields=["action"],
                field_types={"action": str, "parameters": dict}
            )
        )
        
        # Data request schema
        self.register_message_schema(
            MessageSchema(
                "data_request",
                required_fields=["requested_data"],
                field_types={"requested_data": str}
            )
        )
        
        # Status update schema
        self.register_message_schema(
            MessageSchema(
                "status_update",
                required_fields=["status"],
                field_types={"status": str, "details": dict}
            )
        )
        
        # Alert schema
        self.register_message_schema(
            MessageSchema(
                "alert",
                required_fields=["severity", "message"],
                field_types={"severity": str, "message": str},
                allowed_values={"severity": ["low", "medium", "high", "critical"]}
            )
        )
    
    def register_message_schema(self, schema: MessageSchema) -> bool:
        """
        Register a new message schema for validation
        
        Args:
            schema: The message schema to register
            
        Returns:
            True if registered successfully
        """
        try:
            self.message_schemas[schema.message_type] = schema
            logger.debug(f"Registered schema for {schema.message_type}")
            return True
        except Exception as e:
            logger.error(f"Failed to register schema: {e}")
            return False
    
    def _load_history(self):
        """Load communication history with robust error handling"""
        try:
            if self.history_file.exists():
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    try:
                        data = json.load(f)
                        # Convert back to AgentMessage objects
                        for msg_data in data[-self.max_history:]:  # Only load up to max history
                            try:
                                msg = AgentMessage.from_dict(msg_data)
                                self.message_history.append(msg)
                            except ValueError as ve:
                                logger.warning(f"Invalid message data: {ve}")
                            except Exception as e:
                                logger.warning(f"Error processing message: {e}")
                        
                        logger.info(f"Loaded {len(self.message_history)} messages from history")
                    except json.JSONDecodeError:
                        logger.error(f"Corrupted history file: {self.history_file}")
                        self._recover_corrupted_files()
            else:
                logger.info(f"No history file found at {self.history_file}")
        except Exception as e:
            logger.error(f"Failed to load communication history: {e}")
            logger.error(traceback.format_exc())
            # Create an empty history to allow system to continue
            self.message_history = []
    
    def _recover_corrupted_files(self):
        """Attempt to recover from corrupted files"""
        try:
            # Look for backup files
            backup_files = list(self.backup_dir.glob("agent_communications_*.json"))
            if backup_files:
                # Find most recent backup
                latest_backup = max(backup_files, key=lambda p: p.stat().st_mtime)
                logger.info(f"Attempting recovery from backup: {latest_backup}")
                
                # Read backup and restore
                with open(latest_backup, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.message_history = []
                    for msg_data in data:
                        try:
                            msg = AgentMessage.from_dict(msg_data)
                            self.message_history.append(msg)
                        except Exception:
                            continue
                
                logger.info(f"Recovered {len(self.message_history)} messages from backup")
            else:
                logger.warning("No backup files found for recovery")
                # Create empty history file
                self.message_history = []
                self._save_history()
        except Exception as e:
            logger.error(f"Recovery attempt failed: {e}")
            logger.error(traceback.format_exc())
            self.message_history = []  # Reset to empty as last resort
    
    def _save_history(self):
        """Save communication history with safe file operations"""
        try:
            # Ensure directory exists
            self.data_dir.mkdir(parents=True, exist_ok=True)
            
            # Create backup of current file if it exists
            if self.history_file.exists():
                backup_name = f"agent_communications_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                backup_path = self.backup_dir / backup_name
                try:
                    # Keep only last 10 backups
                    backup_files = list(self.backup_dir.glob("agent_communications_*.json"))
                    if len(backup_files) >= 10:
                        oldest = min(backup_files, key=lambda p: p.stat().st_mtime)
                        oldest.unlink()
                    
                    # Copy current to backup
                    with open(self.history_file, 'r', encoding='utf-8') as src, \
                         open(backup_path, 'w', encoding='utf-8') as dst:
                        dst.write(src.read())
                except Exception as e:
                    logger.warning(f"Failed to create backup: {e}")
            
            # Convert to serializable format
            with self.lock:  # Thread-safe access to message_history
                history_data = [msg.to_dict() for msg in self.message_history[-self.max_history:]]
            
            # Use atomic write pattern
            with tempfile.NamedTemporaryFile('w', dir=self.data_dir, delete=False, encoding='utf-8') as f:
                json.dump(history_data, f, indent=2, default=str)
                temp_path = f.name
            
            # Rename temp file to actual file
            os.replace(temp_path, self.history_file)
            logger.debug(f"Saved {len(history_data)} messages to history")
            
        except Exception as e:
            logger.error(f"Failed to save history: {e}")
            logger.error(traceback.format_exc())
    
    def register_agent(self, agent_name: str, agent_instance: Any) -> bool:
        """
        Register an agent with the communication hub
        
        Args:
            agent_name: Unique name for the agent
            agent_instance: Reference to the agent object
            
        Returns:
            True if registration was successful
        """
        try:
            with self.lock:
                if agent_name in self.agents:
                    logger.warning(f"Agent {agent_name} already registered - replacing")
                
                self.agents[agent_name] = agent_instance
                # Initialize subscription list if needed
                if agent_name not in self.subscriptions:
                    self.subscriptions[agent_name] = []
                    
                logger.info(f"Agent {agent_name} registered")
                return True
        except Exception as e:
            logger.error(f"Failed to register agent {agent_name}: {e}")
            logger.error(traceback.format_exc())
            return False
    
    def unregister_agent(self, agent_name: str) -> bool:
        """
        Unregister an agent from the hub
        
        Args:
            agent_name: Name of the agent to unregister
            
        Returns:
            True if successful
        """
        try:
            with self.lock:
                if agent_name in self.agents:
                    del self.agents[agent_name]
                    # Keep subscriptions for possible later re-registration
                    logger.info(f"Agent {agent_name} unregistered")
                    return True
                else:
                    logger.warning(f"Agent {agent_name} not found, can't unregister")
                    return False
        except Exception as e:
            logger.error(f"Error unregistering agent {agent_name}: {e}")
            logger.error(traceback.format_exc())
            return False
    
    def get_registered_agents(self) -> List[str]:
        """
        Get list of registered agent names
        
        Returns:
            List of agent names
        """
        with self.lock:
            return list(self.agents.keys())
    
    async def subscribe(self, agent_name: str, event_type: str) -> bool:
        """
        Subscribe an agent to a specific event type
        
        Args:
            agent_name: Name of the agent
            event_type: Type of event to subscribe to
            
        Returns:
            True if subscription was successful
        """
        try:
            with self.lock:
                # Initialize subscription list if needed
                if agent_name not in self.subscriptions:
                    if agent_name not in self.agents:
                        logger.warning(f"Cannot subscribe unknown agent {agent_name} to {event_type}")
                        return False
                    self.subscriptions[agent_name] = []
                
                # Add subscription if not already subscribed
                if event_type not in self.subscriptions[agent_name]:
                    self.subscriptions[agent_name].append(event_type)
                    logger.debug(f"{agent_name} subscribed to {event_type}")
                    return True
                else:
                    logger.debug(f"{agent_name} already subscribed to {event_type}")
                    return True
        except Exception as e:
            logger.error(f"Error in subscribe: {e}")
            logger.error(traceback.format_exc())
            return False
    
    def unsubscribe(self, agent_name: str, event_type: str) -> bool:
        """
        Unsubscribe an agent from an event type
        
        Args:
            agent_name: Name of the agent
            event_type: Type of event to unsubscribe from
            
        Returns:
            True if unsubscription was successful
        """
        try:
            with self.lock:
                if agent_name in self.subscriptions:
                    if event_type in self.subscriptions[agent_name]:
                        self.subscriptions[agent_name].remove(event_type)
                        logger.debug(f"{agent_name} unsubscribed from {event_type}")
                        return True
            
            logger.debug(f"{agent_name} was not subscribed to {event_type}")
            return False
        except Exception as e:
            logger.error(f"Error in unsubscribe: {e}")
            logger.error(traceback.format_exc())
            return False
    
    def get_subscriptions(self, agent_name: str = None) -> Dict[str, List[str]]:
        """
        Get current subscriptions
        
        Args:
            agent_name: Optional name to filter by specific agent
            
        Returns:
            Dictionary of agent subscriptions
        """
        with self.lock:
            if agent_name:
                return {agent_name: self.subscriptions.get(agent_name, [])}
            return copy.deepcopy(self.subscriptions)
    
    async def send_message(self, sender: str, recipient: str, message_type: str, 
                    content: Any, priority: int = 5, timeout: int = 30) -> Optional[str]:
        """
        Send a message from one agent to another with timeout
        
        Args:
            sender: Agent sending the message
            recipient: Intended recipient
            message_type: Type of message
            content: Message payload
            priority: Priority level (1-10)
            timeout: Processing timeout in seconds
            
        Returns:
            Message ID if successful, None if failed
        """
        try:
            # Validate message content against schema if one exists
            if message_type in self.message_schemas:
                valid, error = self.message_schemas[message_type].validate(content)
                if not valid:
                    logger.warning(f"Invalid message from {sender}: {error}")
                    return None
            
            message = AgentMessage(sender, recipient, message_type, content, priority, timeout)
            
            # Check if recipient exists
            with self.lock:
                if recipient not in self.agents and recipient != "all":
                    logger.warning(f"Recipient {recipient} not found for message from {sender}")
                    # Queue for later delivery if system allows
                    message.status = "deferred"
            
            # Check back-pressure before queueing
            with self.back_pressure_lock:
                if self.back_pressure_active and priority < 8:  # Allow high-priority messages
                    logger.warning(f"Message {message.id} rejected due to back-pressure")
                    return None
            
            try:
                await asyncio.wait_for(
                    self.message_queue.put(message),
                    timeout=0.1  # Short timeout for queue insertion
                )
                logger.debug(f"Queued message {message.id} from {sender} to {recipient}")
                return message.id
            except (QueueFull, AsyncTimeoutError) as e:
                logger.warning(f"Message queue full or timeout: {e}")
                return None
        except Exception as e:
            logger.error(f"Error in send_message: {e}")
            logger.error(traceback.format_exc())
            return None
    
    @asynccontextmanager
    async def _check_back_pressure(self, priority: int) -> bool:
        """Context manager to handle back-pressure checks and updates
        
        Args:
            priority: Message priority level
            
        Yields:
            True if message should be processed, False if rejected
        """
        try:
            with self.back_pressure_lock:
                if self.back_pressure_active and priority < 8:
                    logger.warning(f"Back-pressure active, rejecting priority {priority} message")
                    yield False
                else:
                    yield True
        finally:
            # Update back-pressure state after processing
            queue_size = self.message_queue.qsize()
            queue_capacity = self.message_queue.maxsize
            queue_ratio = queue_size / queue_capacity
            
            with self.back_pressure_lock:
                if not self.back_pressure_active and queue_ratio >= self.queue_high_water_mark:
                    self.back_pressure_active = True
                    logger.warning(f"Back-pressure activated at {queue_ratio:.1%} capacity")
                elif self.back_pressure_active and queue_ratio <= self.queue_low_water_mark:
                    self.back_pressure_active = False
                    logger.info(f"Back-pressure released at {queue_ratio:.1%} capacity")
    
    async def broadcast(self, sender: str, event_type: str, content: Any) -> int:
        """
        Broadcast an event to all subscribed agents
        
        Args:
            sender: Agent sending the event
            event_type: Type of event
            content: Event data
            
        Returns:
            Number of recipients
        """
        try:
            recipients = []
            
            # Get subscribed agents
            with self.lock:
                for agent_name, subscriptions in self.subscriptions.items():
                    if event_type in subscriptions:
                        recipients.append(agent_name)
            
            # Send to each recipient
            sent_count = 0
            for recipient in recipients:
                try:
                    msg_id = await self.send_message(
                        sender=sender,
                        recipient=recipient,
                        message_type=event_type,
                        content=content,
                        priority=5  # Default priority for broadcasts
                    )
                    if msg_id:
                        sent_count += 1
                except Exception as e:
                    logger.error(f"Error sending broadcast to {recipient}: {e}")
                    continue
            
            return sent_count
        except Exception as e:
            logger.error(f"Error in broadcast: {e}")
            return 0
    
    def _should_retry_message(self, message: AgentMessage) -> bool:
        """
        Determine if a failed message should be retried
        
        Args:
            message: The message that failed
            
        Returns:
            True if should retry
        """
        # Don't retry if max retries reached
        if message.retry_count >= message.max_retries:
            return False
        
        # Don't retry certain message types or statuses
        if message.status == "timeout":
            # Timeout messages are worth retrying
            return True
        elif message.status == "error":
            # Retry only specific error types
            error_type = None
            if isinstance(message.error, dict) and "type" in message.error:
                error_type = message.error["type"]
            elif isinstance(message.error, str) and ":" in message.error:
                error_type = message.error.split(":", 1)[0]
            
            # Retry for temporary errors
            retriable_errors = ["ConnectionError", "Timeout", "TemporaryFailure", "ResourceUnavailable"]
            return any(err in str(error_type) for err in retriable_errors)
            
        return False
    
    def _process_message(self, message: AgentMessage) -> bool:
        """
        Process a single message with timeout handling
        
        Args:
            message: The message to process
            
        Returns:
            True if processed successfully
        """
        start_time = time.time()
        try:
            # Check if recipient exists
            with self.lock:
                if message.recipient not in self.agents:
                    message.status = "failed"
                    message.error = {"type": "RecipientNotFound", "message": f"Agent {message.recipient} not found"}
                    return False
                
                recipient_agent = self.agents[message.recipient]
            
            # Set up a timeout mechanism
            def process_with_timeout(agent, msg, result_dict):
                try:
                    # Check if agent has process_message method
                    if hasattr(agent, "process_message"):
                        response = agent.process_message(
                            msg.sender,
                            msg.message_type,
                            msg.content
                        )
                    else:
                        # Fallback to general process method
                        context = {
                            "sender": msg.sender,
                            "message_type": msg.message_type,
                            "content": msg.content
                        }
                        response = agent.process(f"message from {msg.sender}", context)
                    
                    result_dict["response"] = response
                    result_dict["status"] = "completed"
                except Exception as e:
                    logger.error(f"Error in agent message processing: {e}")
                    logger.error(traceback.format_exc())
                    result_dict["status"] = "error"
                    result_dict["response"] = {"error": str(e)}
                    result_dict["error"] = {"type": type(e).__name__, "message": str(e)}
            
            # Use a dict to store results from the thread
            result = {"status": "timeout", "response": None, "error": None}
            
            # Start processing in a separate thread
            thread = threading.Thread(
                target=process_with_timeout,
                args=(recipient_agent, message, result)
            )
            thread.daemon = True
            thread.start()
            
            # Wait for the thread to complete or timeout
            thread.join(message.timeout)
            
            # Set message status and response
            message.status = result["status"]
            message.response = result["response"]
            message.error = result.get("error")
            
            # Update stats
            self.processing_stats["processed"] += 1
            
            if message.status == "timeout":
                logger.warning(f"Message processing timed out: {message.id}")
                message.error = {"type": "Timeout", "message": f"Processing timed out after {message.timeout}s"}
                self.processing_stats["timeouts"] += 1
                
                # Should we retry?
                if self._should_retry_message(message):
                    message.retry_count += 1
                    self.processing_stats["retries"] += 1
                    logger.info(f"Retrying message {message.id} (attempt {message.retry_count})")
                    self.message_queue.put(message)
                
                return False
            
            elif message.status == "error":
                self.processing_stats["errors"] += 1
                
                # Should we retry?
                if self._should_retry_message(message):
                    message.retry_count += 1
                    self.processing_stats["retries"] += 1
                    logger.info(f"Retrying message {message.id} (attempt {message.retry_count})")
                    self.message_queue.put(message)
            
            return message.status == "completed"
            
        except Exception as e:
            logger.error(f"Error processing message: {e}")
            logger.error(traceback.format_exc())
            message.status = "error"
            message.error = {"type": type(e).__name__, "message": str(e)}
            message.response = {"error": str(e)}
            self.processing_stats["errors"] += 1
            return False
        
        finally:
            # Calculate processing time
            processing_time = time.time() - start_time
            message.processing_time = processing_time
            
            # Update average processing time
            prev_avg = self.processing_stats["avg_processing_time"]
            processed = self.processing_stats["processed"]
            if processed > 1:
                self.processing_stats["avg_processing_time"] = prev_avg + (processing_time - prev_avg) / processed
            else:
                self.processing_stats["avg_processing_time"] = processing_time
            
            logger.debug(f"Message processed in {processing_time:.2f}s: {message.id}")
            
            # Save to history
            with self.lock:
                self.message_history.append(message)
                
                # Trim history if too large
                if len(self.message_history) > self.max_history:
                    overflow = len(self.message_history) - self.max_history
                    self.message_history = self.message_history[overflow:]
                
                if len(self.message_history) % 10 == 0:  # Save every 10 messages
                    self._save_history()
                
                # Call any registered event hooks
                if message.status in self.event_hooks:
                    for hook in self.event_hooks[message.status]:
                        try:
                            hook(message)
                        except Exception as e:
                            logger.error(f"Error in event hook: {e}")
    
    def register_event_hook(self, event_type: str, callback: Callable[[AgentMessage], None]) -> bool:
        """
        Register a callback for message events
        
        Args:
            event_type: Message status to hook (completed, error, timeout)
            callback: Function to call with the message
            
        Returns:
            True if registered successfully
        """
        try:
            with self.lock:
                if event_type not in self.event_hooks:
                    self.event_hooks[event_type] = []
                self.event_hooks[event_type].append(callback)
            return True
        except Exception as e:
            logger.error(f"Error registering event hook: {e}")
            return False
    
    async def start(self) -> bool:
        """Start the communication hub"""
        try:
            if self.running:
                logger.warning("Communication Hub already running")
                return True
            
            self.running = True
            # Start queue processor as background task
            self.processor_task = asyncio.create_task(self._process_queue())
            
            logger.info("Communication Hub started")
            return True
        except Exception as e:
            logger.error(f"Error starting communication hub: {e}")
            logger.error(traceback.format_exc())
            return False
    
    async def stop(self, timeout: int = 5) -> bool:
        """Stop the communication hub"""
        try:
            if not self.running:
                logger.warning("Communication Hub already stopped")
                return True
            
            self.running = False
            if hasattr(self, 'processor_task'):
                try:
                    await asyncio.wait_for(self.processor_task, timeout=timeout)
                except AsyncTimeoutError:
                    logger.warning("Processor task did not terminate cleanly")
            
            # Save any remaining history
            self._save_history()
            logger.info("Communication Hub stopped")
            return True
        except Exception as e:
            logger.error(f"Error stopping communication hub: {e}")
            logger.error(traceback.format_exc())
            return False
    
    async def _process_queue(self) -> None:
        """Process messages from the queue with robust error handling"""
        while self.running:
            try:
                # Check queue size and manage back-pressure
                queue_size = self.message_queue.qsize()
                queue_capacity = self.message_queue.maxsize
                queue_ratio = queue_size / queue_capacity

                with self.back_pressure_lock:
                    if not self.back_pressure_active and queue_ratio >= self.queue_high_water_mark:
                        self.back_pressure_active = True
                        logger.warning(f"Back-pressure activated at {queue_ratio:.1%} capacity")
                    elif self.back_pressure_active and queue_ratio <= self.queue_low_water_mark:
                        self.back_pressure_active = False
                        logger.info(f"Back-pressure released at {queue_ratio:.1%} capacity")

                # Get next message with timeout
                try:
                    message = await asyncio.wait_for(self.message_queue.get(), timeout=1.0)
                except AsyncTimeoutError:
                    # Expected timeout, continue loop
                    continue
                
                try:
                    await self._process_message_async(message)
                finally:
                    self.message_queue.task_done()
                
            except Exception as e:
                logger.error(f"Error in message queue processing: {e}")
                logger.error(traceback.format_exc())
                await asyncio.sleep(0.1)  # Prevent tight error loop
                continue
    
    async def update_shared_context(self, key: str, value: Any, agent_name: str) -> bool:
        """
        Update shared context that all agents can access
        
        Args:
            key: Context key
            value: Context value
            agent_name: Name of the updating agent
            
        Returns:
            True if updated successfully
        """
        try:
            with self.lock:
                prev_value = None
                if key in self.shared_context:
                    prev_value = self.shared_context[key].get("value")
                    
                self.shared_context[key] = {
                    "value": value,
                    "updated_by": agent_name,
                    "timestamp": datetime.now().isoformat(),
                    "previous_value": prev_value
                }
            
            # Notify interested agents
            await self.broadcast(agent_name, "context_update", {"key": key, "value": value})
            return True
        except Exception as e:
            logger.error(f"Error updating shared context: {e}")
            logger.error(traceback.format_exc())
            return False
    
    def get_shared_context(self, key: str = None) -> Any:
        """
        Get shared context
        
        Args:
            key: Specific context key to get, or None for all
            
        Returns:
            Context value or dictionary of all context
        """
        try:
            with self.lock:
                if key:
                    return self.shared_context.get(key, {}).get("value")
                return {k: v.get("value") for k, v in self.shared_context.items()}
        except Exception as e:
            logger.error(f"Error getting shared context: {e}")
            logger.error(traceback.format_exc())
            return {} if key is None else None
    
    def get_shared_context_metadata(self, key: str = None) -> Dict:
        """
        Get shared context with metadata
        
        Args:
            key: Specific context key or None for all
            
        Returns:
            Context with metadata
        """
        try:
            with self.lock:
                if key:
                    return self.shared_context.get(key, {})
                return copy.deepcopy(self.shared_context)
        except Exception as e:
            logger.error(f"Error getting context metadata: {e}")
            return {} if key is None else {}
    
    def get_agent_conversations(self, agent1: str, agent2: str, 
                              limit: int = 100, include_content: bool = True) -> List[Dict]:
        """
        Get conversation history between two agents
        
        Args:
            agent1: First agent name
            agent2: Second agent name
            limit: Maximum number of messages to return
            include_content: Whether to include message content
            
        Returns:
            List of conversation messages
        """
        try:
            conversations = []
            with self.lock:
                for msg in reversed(self.message_history):  # Most recent first
                    if (msg.sender == agent1 and msg.recipient == agent2) or \
                       (msg.sender == agent2 and msg.recipient == agent1):
                        msg_dict = {
                            "id": msg.id,
                            "sender": msg.sender,
                            "recipient": msg.recipient,
                            "type": msg.message_type,
                            "status": msg.status,
                            "timestamp": msg.timestamp.isoformat()
                        }
                        
                        if include_content:
                            msg_dict["content"] = msg.content
                            msg_dict["response"] = msg.response
                        
                        conversations.append(msg_dict)
                        
                        if len(conversations) >= limit:
                            break
                            
            return conversations
        except Exception as e:
            logger.error(f"Error getting agent conversations: {e}")
            logger.error(traceback.format_exc())
            return []
    
    def get_message_by_id(self, message_id: str) -> Optional[Dict]:
        """
        Get a specific message by ID
        
        Args:
            message_id: ID of the message to find
            
        Returns:
            Message data or None if not found
        """
        try:
            with self.lock:
                for msg in self.message_history:
                    if msg.id == message_id:
                        return msg.to_dict()
            return None
        except Exception as e:
            logger.error(f"Error getting message: {e}")
            return None
    
    def get_agent_message_history(self, agent_name: str, 
                                limit: int = 50, 
                                direction: str = "both") -> List[Dict]:
        """
        Get message history for a specific agent
        
        Args:
            agent_name: Agent to get history for
            limit: Maximum messages to return
            direction: 'sent', 'received', or 'both'
            
        Returns:
            List of messages
        """
        try:
            messages = []
            with self.lock:
                for msg in reversed(self.message_history):  # Most recent first
                    if ((direction in ["sent", "both"] and msg.sender == agent_name) or
                        (direction in ["received", "both"] and msg.recipient == agent_name)):
                        messages.append(msg.to_dict())
                        if len(messages) >= limit:
                            break
            return messages
        except Exception as e:
            logger.error(f"Error getting agent message history: {e}")
            return []
    
    def get_communication_stats(self) -> Dict[str, Any]:
        """
        Get communication statistics
        
        Returns:
            Dictionary of statistics
        """
        try:
            with self.lock:
                stats = {
                    "total_messages": len(self.message_history),
                    "agents_registered": len(self.agents),
                    "message_types": {},
                    "agent_activity": {},
                    "error_rate": 0,
                    "timeout_rate": 0,
                    "success_rate": 0,
                    "avg_response_time": self.processing_stats["avg_processing_time"],
                    "pending_messages": self.message_queue.qsize(),
                    "retry_rate": 0,
                    "timestamp": datetime.now().isoformat()
                }
                
                error_count = 0
                timeout_count = 0
                success_count = 0
                
                # Calculate stats from recent history
                recent_history = self.message_history[-1000:]  # Last 1000 messages
                
                for msg in recent_history:
                    # Count message types
                    if msg.message_type not in stats["message_types"]:
                        stats["message_types"][msg.message_type] = 0
                    stats["message_types"][msg.message_type] += 1
                    
                    # Count agent activity
                    if msg.sender not in stats["agent_activity"]:
                        stats["agent_activity"][msg.sender] = {"sent": 0, "received": 0, "errors": 0}
                    if msg.recipient not in stats["agent_activity"]:
                        stats["agent_activity"][msg.recipient] = {"sent": 0, "received": 0, "errors": 0}
                    
                    stats["agent_activity"][msg.sender]["sent"] += 1
                    stats["agent_activity"][msg.recipient]["received"] += 1
                    
                    # Count errors and timeouts
                    if msg.status == "error":
                        error_count += 1
                        stats["agent_activity"][msg.recipient]["errors"] += 1
                    elif msg.status == "timeout":
                        timeout_count += 1
                    elif msg.status == "completed":
                        success_count += 1
            
                total_messages = len(recent_history)
                if total_messages > 0:
                    stats["error_rate"] = (error_count / total_messages) * 100
                    stats["timeout_rate"] = (timeout_count / total_messages) * 100
                    stats["success_rate"] = (success_count / total_messages) * 100
                    
                # Add processing stats
                stats.update(self.processing_stats)
                if stats["processed"] > 0:
                    stats["retry_rate"] = (stats["retries"] / stats["processed"]) * 100
                
                return stats
        except Exception as e:
            logger.error(f"Error getting communication stats: {e}")
            logger.error(traceback.format_exc())
            return {"error": str(e)}
    
    def validate_message_schema(self, message_type: str, content: Any) -> Tuple[bool, str]:
        """
        Validate message content against expected schema
        
        Args:
            message_type: Type of message
            content: Message content
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            # Check if we have a schema for this message type
            schema = self.message_schemas.get(message_type)
            if schema:
                return schema.validate(content)
            
            # If no schema defined, use default validation
            if message_type == "data_request" and not isinstance(content, dict):
                return False, "data_request must have a dictionary content"
            
            if message_type == "command" and (not isinstance(content, dict) or "action" not in content):
                return False, "command must have a dictionary with 'action' key"
            
            return True, "Valid"
        except Exception as e:
            logger.error(f"Error validating message schema: {e}")
            logger.error(traceback.format_exc())
            return False, f"Validation error: {str(e)}"
    
    async def process_message_async(self, message: AgentMessage) -> AgentMessage:
        """
        Process a message asynchronously
        
        Args:
            message: Message to process
            
        Returns:
            Processed message with response
        """
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self._process_message_async_wrapper, message)
    
    def _process_message_async_wrapper(self, message: AgentMessage) -> AgentMessage:
        """Wrapper for async message processing"""
        self._process_message(message)
        return message
    
    def clear_stale_messages(self, age_hours: int = 24) -> int:
        """
        Remove old messages to prevent memory bloat
        
        Args:
            age_hours: Age threshold in hours
            
        Returns:
            Number of messages removed
        """
        try:
            cutoff_time = datetime.now().timestamp() - (age_hours * 3600)
            removed_count = 0
            
            with self.lock:
                new_history = []
                for msg in self.message_history:
                    if msg.timestamp.timestamp() > cutoff_time:
                        new_history.append(msg)
                    else:
                        removed_count += 1
                
                self.message_history = new_history
                
                # Save the trimmed history
                if removed_count > 0:
                    self._save_history()
                    
            return removed_count
        except Exception as e:
            logger.error(f"Error clearing stale messages: {e}")
            logger.error(traceback.format_exc())
            return 0

# Global communication hub instance
comm_hub = CommunicationHub()

# Helper functions for agents to use
async def send_to_agent(sender: str, recipient: str, message_type: str, 
                data: Any = None, priority: int = 5) -> Optional[str]:
    """
    Send a message to another agent
    
    Args:
        sender: Sending agent name
        recipient: Receiving agent name
        message_type: Type of message
        data: Message content
        priority: Message priority
        
    Returns:
        Message ID if successful
    """
    return await comm_hub.send_message(sender, recipient, message_type, data, priority)

async def broadcast_event(sender: str, event_type: str, data: Any = None) -> int:
    """
    Broadcast an event to subscribed agents
    
    Args:
        sender: Sending agent name
        event_type: Type of event
        data: Event data
        
    Returns:
        Number of recipients
    """
    return await comm_hub.broadcast(sender, event_type, data)

async def share_context(key: str, value: Any, agent_name: str) -> bool:
    """
    Share context with other agents
    
    Args:
        key: Context key
        value: Context value
        agent_name: Name of sharing agent
        
    Returns:
        True if successful
    """
    return await comm_hub.update_shared_context(key, value, agent_name)

def get_context(key: str = None) -> Any:
    """
    Get shared context
    
    Args:
        key: Specific context key or None for all
        
    Returns:
        Context value(s)
    """
    return comm_hub.get_shared_context(key)

async def send_and_wait(sender: str, recipient: str, 
                      message_type: str, data: Any, 
                      timeout: int = 30) -> Dict[str, Any]:
    """
    Send a message and wait for response (async version)
    
    Args:
        sender: Sending agent name
        recipient: Receiving agent name
        message_type: Type of message
        data: Message content
        timeout: Timeout in seconds
        
    Returns:
        Message response
    """
    message = AgentMessage(sender, recipient, message_type, data)
    message.timeout = timeout
    
    processed_message = await comm_hub.process_message_async(message)
    
    return {
        "status": processed_message.status,
        "response": processed_message.response,
        "processing_time": processed_message.processing_time
    }

# Testing function
async def test_communication_hub():
    """Test the communication hub functionality"""
    try:
        logger.info("Testing communication hub...")
        
        # Create test agents
        class TestAgent:
            def __init__(self, name):
                self.name = name
                self.received_messages = []
                
            async def process_message(self, sender, message_type, content):
                self.received_messages.append((sender, message_type, content))
                return {"status": "received", "agent": self.name}
        
        # Create and register test agents
        agent1 = TestAgent("agent1")
        agent2 = TestAgent("agent2")
        
        comm_hub.register_agent("agent1", agent1)
        comm_hub.register_agent("agent2", agent2)
        
        # Register schema
        test_schema = MessageSchema(
            "test_message", 
            required_fields=["data"],
            field_types={"data": str}
        )
        comm_hub.register_message_schema(test_schema)
        
        # Subscribe agents to events
        await comm_hub.subscribe("agent1", "test_event")
        await comm_hub.subscribe("agent2", "test_event")
        
        # Start the communication hub
        await comm_hub.start()
        
        # Send messages
        msg_id = await comm_hub.send_message("agent1", "agent2", "test_message", {"data": "Hello"})
        
        # Wait for processing
        await asyncio.sleep(1)
        
        # Check if message was received
        if len(agent2.received_messages) > 0:
            logger.info("Message successfully sent and received")
        else:
            logger.warning("Message not received")
            
        # Broadcast event
        recipients = await comm_hub.broadcast("agent1", "test_event", {"event_data": "Something happened"})
        logger.info(f"Broadcast sent to {recipients} agents")
        
        # Test shared context
        await comm_hub.update_shared_context("test_key", "test_value", "agent1")
        context = comm_hub.get_shared_context("test_key")
        logger.info(f"Shared context value: {context}")
        
        # Stop the hub
        await comm_hub.stop()
        
        logger.info("Communication hub test completed")
        return True
        
    except Exception as e:
        logger.error(f"Test error: {e}")
        logger.error(traceback.format_exc())
        # Make sure to stop the hub even on error
        if comm_hub.running:
            await comm_hub.stop()
        return False

if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(level=logging.INFO)
    # Run the test
    asyncio.run(test_communication_hub())
