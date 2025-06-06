"""
NovaOps Advanced Memory Sharing System
Provides a unified memory interface for cross-module communication and shared state
"""

import os
import json
import logging
import time
import uuid
import asyncio
import pickle
from typing import Dict, List, Optional, Any, Union, Tuple, Set, Generic, TypeVar, Callable
from datetime import datetime, timedelta
from pathlib import Path
from enum import Enum
import threading
import re

# Add project root to path for imports
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('novaops.memory_sharing')

# Type variable for generic memory item
T = TypeVar('T')

class MemorySource(Enum):
    """Sources of memory entries"""
    USER_INPUT = "user_input"
    AI_GENERATED = "ai_generated"
    DISCORD = "discord"
    SYSTEM = "system"
    TASK_MANAGER = "task_manager"
    CRISIS_PROTOCOL = "crisis_protocol"
    FINANCE = "finance"
    LEGAL = "legal"
    MARKETING = "marketing"
    STRATEGY = "strategy"
    EXTERNAL_API = "external_api"
    MYSTIVERSE = "mystiverse"
    WAR_ROOM = "war_room"
    BRAND = "brand"

class MemoryPriority(Enum):
    """Priority levels for memory entries"""
    CRITICAL = "critical"  # Must be preserved (e.g., key system settings)
    HIGH = "high"          # Important data (e.g., active crisis info)
    MEDIUM = "medium"      # Standard priority 
    LOW = "low"            # Less important, can be pruned
    ARCHIVAL = "archival"  # Historical data, archive rather than delete

class MemoryVisibility(Enum):
    """Visibility scope for memory entries"""
    PUBLIC = "public"        # Visible to all modules and users
    INTERNAL = "internal"    # Visible to all modules but not external users
    RESTRICTED = "restricted"  # Only visible to specific modules/roles
    PRIVATE = "private"      # Only visible to the creating module/user

class MemoryRecord(Generic[T]):
    """Memory record with metadata"""
    
    def __init__(self, 
                 key: str,
                 value: T,
                 source: MemorySource,
                 priority: MemoryPriority = MemoryPriority.MEDIUM,
                 visibility: MemoryVisibility = MemoryVisibility.INTERNAL,
                 tags: Optional[List[str]] = None,
                 ttl_seconds: Optional[int] = None,
                 owner_id: Optional[str] = None,
                 metadata: Optional[Dict[str, Any]] = None):
        
        self.id = str(uuid.uuid4())
        self.key = key
        self.value = value
        self.source = source
        self.priority = priority
        self.visibility = visibility
        self.tags = tags or []
        self.created_at = datetime.now().isoformat()
        self.updated_at = self.created_at
        self.accessed_at = None
        self.expires_at = (datetime.now() + timedelta(seconds=ttl_seconds)).isoformat() if ttl_seconds else None
        self.access_count = 0
        self.owner_id = owner_id
        self.metadata = metadata or {}
    
    def is_expired(self) -> bool:
        """Check if record is expired"""
        if not self.expires_at:
            return False
        return datetime.fromisoformat(self.expires_at) < datetime.now()
    
    def record_access(self) -> None:
        """Update access metadata"""
        self.accessed_at = datetime.now().isoformat()
        self.access_count += 1
    
    def update_value(self, value: T) -> None:
        """Update record value"""
        self.value = value
        self.updated_at = datetime.now().isoformat()
    
    def extend_ttl(self, seconds: int) -> None:
        """Extend time-to-live"""
        if self.expires_at:
            expiry = datetime.fromisoformat(self.expires_at)
        else:
            expiry = datetime.now()
        
        new_expiry = expiry + timedelta(seconds=seconds)
        self.expires_at = new_expiry.isoformat()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary (uses pickle for complex values)"""
        result = {
            "id": self.id,
            "key": self.key,
            "source": self.source.value,
            "priority": self.priority.value,
            "visibility": self.visibility.value,
            "tags": self.tags,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "accessed_at": self.accessed_at,
            "expires_at": self.expires_at,
            "access_count": self.access_count,
            "owner_id": self.owner_id,
            "metadata": self.metadata
        }
        
        # Handle value separately to support complex objects
        try:
            if isinstance(self.value, (str, int, float, bool, type(None))):
                result["value"] = self.value
                result["value_type"] = "native"
            else:
                result["value"] = pickle.dumps(self.value).hex()
                result["value_type"] = "pickle"
        except Exception as e:
            logger.error(f"Error serializing memory value: {e}")
            result["value"] = str(self.value)
            result["value_type"] = "string"
        
        return result
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'MemoryRecord':
        """Create from dictionary"""
        # Handle value based on type
        value_type = data.get("value_type", "native")
        if value_type == "pickle":
            try:
                value = pickle.loads(bytes.fromhex(data["value"]))
            except Exception as e:
                logger.error(f"Error deserializing memory value: {e}")
                value = data["value"]
        else:
            value = data["value"]
        
        # Create record
        record = cls(
            key=data["key"],
            value=value,
            source=MemorySource(data["source"]),
            priority=MemoryPriority(data["priority"]),
            visibility=MemoryVisibility(data["visibility"]),
            tags=data.get("tags", []),
            owner_id=data.get("owner_id")
        )
        
        # Set additional fields
        record.id = data.get("id", record.id)
        record.created_at = data.get("created_at", record.created_at)
        record.updated_at = data.get("updated_at", record.updated_at)
        record.accessed_at = data.get("accessed_at")
        record.expires_at = data.get("expires_at")
        record.access_count = data.get("access_count", 0)
        record.metadata = data.get("metadata", {})
        
        return record

class MemorySharingSystem:
    """Cross-module memory sharing system for NovaOps"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize memory sharing system"""
        self.config = config or self._default_config()
        
        # Storage directories
        self.storage_path = Path("data/memory_sharing")
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        # In-memory storage
        self.memories: Dict[str, MemoryRecord] = {}  # key -> record
        self.key_by_tag: Dict[str, Set[str]] = {}    # tag -> set of keys
        self.key_by_source: Dict[MemorySource, Set[str]] = {}  # source -> set of keys
        
        # Event listeners
        self.listeners: Dict[str, List[callable]] = {}  # event -> list of callbacks
        
        # Module synchronization
        self.module_locks: Dict[str, asyncio.Lock] = {}  # module -> lock
        self.module_states: Dict[str, Dict[str, Any]] = {}  # module -> state
        self.sync_queues: Dict[str, asyncio.Queue] = {}  # module -> queue
        self.state_versions: Dict[str, int] = {}  # module -> version number
        self.pending_updates: Dict[str, List[Dict[str, Any]]] = {}  # module -> pending updates
        self.conflict_handlers: Dict[str, Callable] = {}  # module -> conflict handler
        
        # Real-time sync
        self.sync_interval = 0.1  # 100ms
        self.sync_enabled = True
        self.sync_task = None
        
        # Load memories
        self._load_memories()
        
        # Start maintenance and sync tasks
        if self.config["auto_maintenance"]["enabled"]:
            if asyncio.get_event_loop().is_running():
                asyncio.create_task(self._maintenance_loop())
                self.sync_task = asyncio.create_task(self._realtime_sync_loop())
            else:
                # Use regular thread for background tasks
                thread = threading.Thread(target=self._thread_maintenance_loop)
                thread.daemon = True
                thread.start()
                
                thread = threading.Thread(target=self._thread_realtime_sync_loop)
                thread.daemon = True
                thread.start()
        
        logger.info("Memory sharing system initialized")
    
    def _default_config(self) -> Dict[str, Any]:
        """Default memory system configuration"""
        return {
            "auto_maintenance": {
                "enabled": True,
                "interval_seconds": 3600,  # 1 hour
                "prune_expired": True,
                "backup_interval_hours": 24
            },
            "default_ttl": {
                "critical": None,  # No expiration
                "high": 2592000,  # 30 days
                "medium": 604800,  # 7 days
                "low": 86400,      # 1 day
                "archival": None   # No expiration
            },
            "storage": {
                "persist_to_disk": True,
                "compression": True,
                "max_memory_size": 1000  # Maximum records before pruning
            },
            "events": {
                "enabled": True,
                "log_access": True
            }
        }
    
    def _load_memories(self) -> None:
        """Load memories from storage"""
        memory_file = self.storage_path / "shared_memories.json"
        if not memory_file.exists():
            return
        
        try:
            data = json.loads(memory_file.read_text())
            
            # Load memories
            for memory_data in data.get("memories", []):
                try:
                    memory = MemoryRecord.from_dict(memory_data)
                    # Skip already expired memories
                    if memory.is_expired():
                        continue
                    self._index_memory(memory)
                except Exception as e:
                    logger.error(f"Error loading memory record: {e}")
            
            logger.info(f"Loaded {len(self.memories)} memory records")
        except Exception as e:
            logger.error(f"Failed to load memories: {e}")
    
    def _save_memories(self) -> None:
        """Save memories to storage"""
        if not self.config["storage"]["persist_to_disk"]:
            return
            
        memory_file = self.storage_path / "shared_memories.json"
        try:
            # Filter out expired memories before saving
            memories_to_save = [m for m in self.memories.values() if not m.is_expired()]
            
            data = {
                "memories": [m.to_dict() for m in memories_to_save],
                "updated_at": datetime.now().isoformat()
            }
            memory_file.write_text(json.dumps(data))
            logger.debug(f"Saved {len(memories_to_save)} memory records")
        except Exception as e:
            logger.error(f"Failed to save memories: {e}")
    
    def _backup_memories(self) -> None:
        """Create backup of memories"""
        if not self.config["storage"]["persist_to_disk"]:
            return
            
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = self.storage_path / f"memory_backup_{timestamp}.json"
        
        try:
            # Filter out expired memories
            memories_to_backup = [m for m in self.memories.values() if not m.is_expired()]
            
            data = {
                "memories": [m.to_dict() for m in memories_to_backup],
                "backup_time": datetime.now().isoformat()
            }
            backup_file.write_text(json.dumps(data))
            logger.info(f"Created memory backup with {len(memories_to_backup)} records")
        except Exception as e:
            logger.error(f"Failed to create memory backup: {e}")
    
    def _index_memory(self, memory: MemoryRecord) -> None:
        """Add memory to indexes"""
        # Add to main dictionary
        self.memories[memory.key] = memory
        
        # Index by tags
        for tag in memory.tags:
            if tag not in self.key_by_tag:
                self.key_by_tag[tag] = set()
            self.key_by_tag[tag].add(memory.key)
        
        # Index by source
        if memory.source not in self.key_by_source:
            self.key_by_source[memory.source] = set()
        self.key_by_source[memory.source].add(memory.key)
    
    def _remove_from_indexes(self, memory: MemoryRecord) -> None:
        """Remove memory from indexes"""
        # Remove from tag index
        for tag in memory.tags:
            if tag in self.key_by_tag:
                self.key_by_tag[tag].discard(memory.key)
                if not self.key_by_tag[tag]:
                    del self.key_by_tag[tag]
        
        # Remove from source index
        if memory.source in self.key_by_source:
            self.key_by_source[memory.source].discard(memory.key)
            if not self.key_by_source[memory.source]:
                del self.key_by_source[memory.source]
    
    async def _maintenance_loop(self) -> None:
        """Periodic maintenance tasks"""
        interval = self.config["auto_maintenance"]["interval_seconds"]
        
        while True:
            try:
                # Run maintenance
                self._perform_maintenance()
                
                # Wait for next interval
                await asyncio.sleep(interval)
            except Exception as e:
                logger.error(f"Error in maintenance loop: {e}")
                await asyncio.sleep(interval)
    
    def _thread_maintenance_loop(self) -> None:
        """Threaded version of maintenance loop"""
        interval = self.config["auto_maintenance"]["interval_seconds"]
        
        while True:
            try:
                # Run maintenance
                self._perform_maintenance()
                
                # Wait for next interval
                time.sleep(interval)
            except Exception as e:
                logger.error(f"Error in maintenance loop: {e}")
                time.sleep(interval)
    
    def _perform_maintenance(self) -> None:
        """Maintenance tasks for memory system"""
        # Check if we should create backup
        last_backup_path = self.storage_path / "last_backup_time.txt"
        
        try:
            if last_backup_path.exists():
                last_backup_time = datetime.fromisoformat(last_backup_path.read_text().strip())
                backup_interval = timedelta(hours=self.config["auto_maintenance"]["backup_interval_hours"])
                if datetime.now() - last_backup_time > backup_interval:
                    self._backup_memories()
                    last_backup_path.write_text(datetime.now().isoformat())
            else:
                # First time or missing file
                self._backup_memories()
                last_backup_path.write_text(datetime.now().isoformat())
        except Exception as e:
            logger.error(f"Error checking/creating memory backup: {e}")
        
        # Prune expired memories
        if self.config["auto_maintenance"]["prune_expired"]:
            try:
                expired_count = 0
                for key, memory in list(self.memories.items()):
                    if memory.is_expired():
                        self._remove_from_indexes(memory)
                        del self.memories[key]
                        expired_count += 1
                
                if expired_count > 0:
                    logger.info(f"Pruned {expired_count} expired memory records")
            except Exception as e:
                logger.error(f"Error pruning expired memories: {e}")
        
        # Check memory size limit
        max_size = self.config["storage"]["max_memory_size"]
        if len(self.memories) > max_size:
            try:
                # Calculate how many to remove
                to_remove = len(self.memories) - max_size
                
                # Sort by priority (low first), then access time (oldest first)
                def priority_value(p):
                    values = {
                        MemoryPriority.LOW: 0, 
                        MemoryPriority.MEDIUM: 1,
                        MemoryPriority.HIGH: 2, 
                        MemoryPriority.CRITICAL: 3,
                        MemoryPriority.ARCHIVAL: 4
                    }
                    return values.get(p, 0)
                
                sorted_memories = sorted(
                    self.memories.values(),
                    key=lambda m: (
                        priority_value(m.priority),
                        m.accessed_at or m.created_at
                    )
                )
                
                # Remove lowest priority, oldest accessed items
                for memory in sorted_memories[:to_remove]:
                    # Archive critical or archival memories instead of deleting
                    if memory.priority in [MemoryPriority.CRITICAL, MemoryPriority.ARCHIVAL]:
                        self._archive_memory(memory)
                    else:
                        self._remove_from_indexes(memory)
                        del self.memories[memory.key]
                
                logger.info(f"Pruned {to_remove} memory records due to size limit")
            except Exception as e:
                logger.error(f"Error pruning memories for size: {e}")
        
        # Save after maintenance
        self._save_memories()
    
    def _archive_memory(self, memory: MemoryRecord) -> None:
        """Archive a memory instead of deleting it"""
        archive_dir = self.storage_path / "archives"
        archive_dir.mkdir(exist_ok=True)
        
        try:
            archive_file = archive_dir / f"memory_{memory.id}.json"
            archive_file.write_text(json.dumps(memory.to_dict()))
            logger.debug(f"Archived memory {memory.key} to {archive_file}")
        except Exception as e:
            logger.error(f"Failed to archive memory {memory.key}: {e}")
    
    def store(self, 
              key: str, 
              value: Any, 
              source: Union[str, MemorySource],
              priority: Union[str, MemoryPriority] = MemoryPriority.MEDIUM,
              visibility: Union[str, MemoryVisibility] = MemoryVisibility.INTERNAL,
              tags: Optional[List[str]] = None,
              ttl_seconds: Optional[int] = None,
              owner_id: Optional[str] = None,
              metadata: Optional[Dict[str, Any]] = None) -> str:
        """Store a value in shared memory"""
        # Convert string enums to enum types
        if isinstance(source, str):
            source = MemorySource(source)
        
        if isinstance(priority, str):
            priority = MemoryPriority(priority)
            
        if isinstance(visibility, str):
            visibility = MemoryVisibility(visibility)
        
        # If TTL not specified, use default based on priority
        if ttl_seconds is None:
            priority_name = priority.value
            ttl_seconds = self.config["default_ttl"].get(priority_name)
        
        # Create memory record
        memory = MemoryRecord(
            key=key,
            value=value,
            source=source,
            priority=priority,
            visibility=visibility,
            tags=tags or [],
            ttl_seconds=ttl_seconds,
            owner_id=owner_id,
            metadata=metadata or {}
        )
        
        # If key exists, fire update event before replacing
        is_update = key in self.memories
        if is_update:
            old_value = self.memories[key].value
            self._fire_event("update", {"key": key, "old_value": old_value, "new_value": value})
            self._remove_from_indexes(self.memories[key])
        else:
            self._fire_event("create", {"key": key, "value": value})
        
        # Store and index the memory
        self._index_memory(memory)
        
        # Save to disk if configured
        self._save_memories()
        
        return memory.id
    
    def retrieve(self, 
                key: str, 
                default: Optional[Any] = None,
                requester_id: Optional[str] = None) -> Any:
        """Retrieve a value from shared memory"""
        memory = self.memories.get(key)
        
        if not memory:
            return default
        
        # Check if expired
        if memory.is_expired():
            # Clean up expired memory
            self._remove_from_indexes(memory)
            del self.memories[key]
            return default
        
        # Check visibility
        if memory.visibility == MemoryVisibility.PRIVATE:
            # Only owner can access
            if memory.owner_id != requester_id:
                return default
        elif memory.visibility == MemoryVisibility.RESTRICTED:
            # Check metadata for allowed roles/modules
            allowed = memory.metadata.get("allowed_requesters", [])
            if requester_id and requester_id not in allowed:
                return default
        
        # Update access metrics
        memory.record_access()
        
        # Log access if enabled
        if self.config["events"]["log_access"]:
            if requester_id:
                logger.debug(f"Memory access: {key} by {requester_id}")
        
        # Fire access event
        self._fire_event("access", {"key": key, "requester_id": requester_id})
        
        return memory.value
    
    def delete(self, key: str, requester_id: Optional[str] = None) -> bool:
        """Delete a value from shared memory"""
        if key not in self.memories:
            return False
        
        memory = self.memories[key]
        
        # Check permissions (only owner or system can delete)
        if memory.owner_id and requester_id != memory.owner_id:
            logger.warning(f"Unauthorized deletion attempt for {key} by {requester_id}")
            return False
        
        # Fire delete event
        self._fire_event("delete", {"key": key, "value": memory.value})
        
        # Remove from indexes
        self._remove_from_indexes(memory)
        
        # If critical or archival, archive instead of deleting
        if memory.priority in [MemoryPriority.CRITICAL, MemoryPriority.ARCHIVAL]:
            self._archive_memory(memory)
        
        # Delete from dictionary
        del self.memories[key]
        
        # Save changes
        self._save_memories()
        
        return True
    
    def exists(self, key: str) -> bool:
        """Check if a key exists and is not expired"""
        if key not in self.memories:
            return False
            
        memory = self.memories[key]
        return not memory.is_expired()
    
    def find_by_tag(self, 
                  tag: str, 
                  requester_id: Optional[str] = None,
                  limit: Optional[int] = None) -> Dict[str, Any]:
        """Find all memory entries with a specific tag"""
        results = {}
        
        if tag not in self.key_by_tag:
            return results
        
        # Get keys with this tag
        keys = list(self.key_by_tag[tag])
        count = 0
        
        for key in keys:
            # Skip if missing (could have been deleted elsewhere)
            if key not in self.memories:
                continue
                
            # Get memory and check expiration
            memory = self.memories[key]
            if memory.is_expired():
                continue
            
            # Check visibility
            if memory.visibility == MemoryVisibility.PRIVATE and memory.owner_id != requester_id:
                continue
                
            if memory.visibility == MemoryVisibility.RESTRICTED:
                allowed = memory.metadata.get("allowed_requesters", [])
                if requester_id and requester_id not in allowed:
                    continue
            
            # Add to results
            results[key] = memory.value
            count += 1
            
            # Check limit
            if limit and count >= limit:
                break
        
        return results
    
    def find_by_source(self, 
                     source: Union[str, MemorySource], 
                     requester_id: Optional[str] = None,
                     limit: Optional[int] = None) -> Dict[str, Any]:
        """Find all memory entries from a specific source"""
        results = {}
        
        # Convert string to enum
        if isinstance(source, str):
            source = MemorySource(source)
        
        if source not in self.key_by_source:
            return results
        
        # Get keys for this source
        keys = list(self.key_by_source[source])
        count = 0
        
        for key in keys:
            # Skip if missing
            if key not in self.memories:
                continue
                
            # Get memory and check expiration
            memory = self.memories[key]
            if memory.is_expired():
                continue
            
            # Check visibility
            if memory.visibility == MemoryVisibility.PRIVATE and memory.owner_id != requester_id:
                continue
                
            if memory.visibility == MemoryVisibility.RESTRICTED:
                allowed = memory.metadata.get("allowed_requesters", [])
                if requester_id and requester_id not in allowed:
                    continue
            
            # Add to results
            results[key] = memory.value
            count += 1
            
            # Check limit
            if limit and count >= limit:
                break
        
        return results
    
    def search(self, 
              query: str, 
              requester_id: Optional[str] = None,
              tags: Optional[List[str]] = None,
              source: Optional[Union[str, MemorySource]] = None,
              limit: int = 10) -> Dict[str, Any]:
        """Search memory entries by text query and optional filters"""
        results = {}
        count = 0
        
        # Convert source to enum if needed
        if isinstance(source, str):
            source = MemorySource(source)
        
        # Create a simple pattern for matching
        pattern = re.compile(query, re.IGNORECASE)
        
        # Filter candidate keys
        candidate_keys = set()
        
        # If tags provided, filter by tags
        if tags:
            tag_keys = set()
            for tag in tags:
                tag_keys.update(self.key_by_tag.get(tag, set()))
            candidate_keys = tag_keys
        
        # If source provided, filter by source
        if source:
            source_keys = self.key_by_source.get(source, set())
            if candidate_keys:
                candidate_keys = candidate_keys.intersection(source_keys)
            else:
                candidate_keys = source_keys
        
        # If no filters, search all keys
        if not candidate_keys and not tags and not source:
            candidate_keys = set(self.memories.keys())
        
        # Search through candidates
        for key in candidate_keys:
            # Skip if missing (could have been deleted)
            if key not in self.memories:
                continue
            
            # Get memory and check expiration
            memory = self.memories[key]
            if memory.is_expired():
                continue
            
            # Check visibility
            if memory.visibility == MemoryVisibility.PRIVATE and memory.owner_id != requester_id:
                continue
                
            if memory.visibility == MemoryVisibility.RESTRICTED:
                allowed = memory.metadata.get("allowed_requesters", [])
                if requester_id and requester_id not in allowed:
                    continue
            
            # Check for match in key or string representation of value
            if pattern.search(key) or pattern.search(str(memory.value)):
                results[key] = memory.value
                count += 1
            
            # Check limit
            if limit and count >= limit:
                break
        
        return results
    
    def get_metadata(self, key: str, requester_id: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """Get metadata for a memory entry"""
        if key not in self.memories:
            return None
            
        memory = self.memories[key]
        
        # Check visibility
        if memory.visibility == MemoryVisibility.PRIVATE and memory.owner_id != requester_id:
            return None
            
        if memory.visibility == MemoryVisibility.RESTRICTED:
            allowed = memory.metadata.get("allowed_requesters", [])
            if requester_id and requester_id not in allowed:
                return None
        
        # Return metadata plus stats
        result = memory.metadata.copy()
        result.update({
            "created_at": memory.created_at,
            "updated_at": memory.updated_at,
            "accessed_at": memory.accessed_at,
            "access_count": memory.access_count,
            "expires_at": memory.expires_at,
            "priority": memory.priority.value,
            "visibility": memory.visibility.value,
            "source": memory.source.value,
            "tags": memory.tags,
            "owner_id": memory.owner_id
        })
        
        return result
    
    def update_metadata(self, 
                      key: str, 
                      metadata: Dict[str, Any],
                      requester_id: Optional[str] = None) -> bool:
        """Update metadata for a memory entry"""
        if key not in self.memories:
            return False
            
        memory = self.memories[key]
        
        # Check permissions (only owner can update metadata)
        if memory.owner_id and requester_id != memory.owner_id:
            logger.warning(f"Unauthorized metadata update attempt for {key} by {requester_id}")
            return False
        
        # Update metadata
        memory.metadata.update(metadata)
        
        # Save changes
        self._save_memories()
        
        return True
    
    def add_tag(self, key: str, tag: str, requester_id: Optional[str] = None) -> bool:
        """Add a tag to a memory entry"""
        if key not in self.memories:
            return False
            
        memory = self.memories[key]
        
        # Check permissions (only owner can update tags)
        if memory.owner_id and requester_id != memory.owner_id:
            logger.warning(f"Unauthorized tag addition attempt for {key} by {requester_id}")
            return False
        
        # Check if tag already exists
        if tag in memory.tags:
            return True
            
        # Add tag and update indexes
        memory.tags.append(tag)
        if tag not in self.key_by_tag:
            self.key_by_tag[tag] = set()
        self.key_by_tag[tag].add(key)
        
        # Save changes
        self._save_memories()
        
        return True
    
    def remove_tag(self, key: str, tag: str, requester_id: Optional[str] = None) -> bool:
        """Remove a tag from a memory entry"""
        if key not in self.memories:
            return False
            
        memory = self.memories[key]
        
        # Check permissions (only owner can update tags)
        if memory.owner_id and requester_id != memory.owner_id:
            logger.warning(f"Unauthorized tag removal attempt for {key} by {requester_id}")
            return False
        
        # Check if tag exists
        if tag not in memory.tags:
            return False
            
        # Remove tag and update indexes
        memory.tags.remove(tag)
        if tag in self.key_by_tag:
            self.key_by_tag[tag].discard(key)
            if not self.key_by_tag[tag]:
                del self.key_by_tag[tag]
        
        # Save changes
        self._save_memories()
        
        return True
    
    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about memory usage"""
        # Count by source
        by_source = {}
        for source in MemorySource:
            count = len(self.key_by_source.get(source, set()))
            by_source[source.value] = count
        
        # Count by priority
        by_priority = {}
        for priority in MemoryPriority:
            count = len([m for m in self.memories.values() if m.priority == priority])
            by_priority[priority.value] = count
        
        # Count by visibility
        by_visibility = {}
        for visibility in MemoryVisibility:
            count = len([m for m in self.memories.values() if m.visibility == visibility])
            by_visibility[visibility.value] = count
        
        # Top tags
        tag_counts = {}
        for tag, keys in self.key_by_tag.items():
            tag_counts[tag] = len(keys)
        
        top_tags = sorted(tag_counts.items(), key=lambda x: x[1], reverse=True)[:10]
        
        # Calculate expiration stats
        now = datetime.now()
        expiring_soon = len([
            m for m in self.memories.values() 
            if m.expires_at and datetime.fromisoformat(m.expires_at) < (now + timedelta(days=1))
        ])
        
        return {
            "total_entries": len(self.memories),
            "by_source": by_source,
            "by_priority": by_priority,
            "by_visibility": by_visibility,
            "top_tags": dict(top_tags),
            "expiring_soon": expiring_soon,
            "generated_at": now.isoformat()
        }
    
    def register_listener(self, event: str, callback: callable) -> None:
        """Register an event listener"""
        if not self.config["events"]["enabled"]:
            logger.warning("Events are disabled in configuration")
            return
            
        if event not in self.listeners:
            self.listeners[event] = []
        
        self.listeners[event].append(callback)
        logger.debug(f"Registered listener for event: {event}")
    
    def unregister_listener(self, event: str, callback: callable) -> bool:
        """Unregister an event listener"""
        if event not in self.listeners:
            return False
            
        if callback in self.listeners[event]:
            self.listeners[event].remove(callback)
            logger.debug(f"Unregistered listener for event: {event}")
            return True
        
        return False
    
    def _fire_event(self, event: str, data: Dict[str, Any]) -> None:
        """Fire an event to registered listeners"""
        if not self.config["events"]["enabled"]:
            return
            
        if event not in self.listeners:
            return
            
        for callback in self.listeners[event]:
            try:
                callback(event, data)
            except Exception as e:
                logger.error(f"Error in event listener for {event}: {e}")

    async def register_module(self, module_name: str, conflict_handler: Optional[Callable] = None) -> None:
        """Register a module for synchronization"""
        if module_name not in self.module_locks:
            self.module_locks[module_name] = asyncio.Lock()
            self.module_states[module_name] = {}
            self.sync_queues[module_name] = asyncio.Queue()
            self.state_versions[module_name] = 0
            self.pending_updates[module_name] = []
            if conflict_handler:
                self.conflict_handlers[module_name] = conflict_handler
            logger.info(f"Registered module for sync: {module_name}")

    async def update_module_state(self, module_name: str, state: Dict[str, Any], version: Optional[int] = None) -> None:
        """Update a module's state with version control"""
        if module_name not in self.module_locks:
            await self.register_module(module_name)
            
        async with self.module_locks[module_name]:
            current_version = self.state_versions[module_name]
            
            # If version is provided, check for conflicts
            if version is not None and version < current_version:
                # Handle conflict
                if module_name in self.conflict_handlers:
                    state = await self.conflict_handlers[module_name](
                        current_state=self.module_states[module_name],
                        new_state=state,
                        current_version=current_version,
                        new_version=version
                    )
                else:
                    # Default conflict resolution: newer version wins
                    logger.warning(f"State conflict detected for {module_name}. Using newer version.")
                    return
            
            # Update state and version
            old_state = self.module_states[module_name].copy()
            self.module_states[module_name].update(state)
            self.state_versions[module_name] += 1
            
            # Queue update for sync
            update = {
                'type': 'state_change',
                'old_state': old_state,
                'new_state': self.module_states[module_name].copy(),
                'version': self.state_versions[module_name]
            }
            
            await self.sync_queues[module_name].put(update)
            self.pending_updates[module_name].append(update)

    async def _realtime_sync_loop(self) -> None:
        """Real-time state synchronization loop"""
        while self.sync_enabled:
            try:
                # Process all pending updates
                for module_name in list(self.pending_updates.keys()):
                    if not self.pending_updates[module_name]:
                        continue
                        
                    async with self.module_locks[module_name]:
                        updates = self.pending_updates[module_name]
                        self.pending_updates[module_name] = []
                        
                        for update in updates:
                            # Notify listeners of state change
                            self._fire_event(
                                f"module_state_change.{module_name}",
                                {
                                    'module': module_name,
                                    'old_state': update['old_state'],
                                    'new_state': update['new_state'],
                                    'version': update['version']
                                }
                            )
                            
                            # Store state change in memory
                            key = f"module_state:{module_name}:{datetime.now().isoformat()}"
                            self.store(
                                key=key,
                                value=update['new_state'],
                                source=MemorySource.SYSTEM,
                                priority=MemoryPriority.HIGH,
                                tags=[f"module:{module_name}", "state_change"],
                                ttl_seconds=3600,  # 1 hour
                                metadata={
                                    'version': update['version'],
                                    'timestamp': datetime.now().isoformat()
                                }
                            )
                
                await asyncio.sleep(self.sync_interval)
            except Exception as e:
                logger.error(f"Error in real-time sync loop: {e}")
                await asyncio.sleep(1)

    def _thread_realtime_sync_loop(self) -> None:
        """Threaded version of real-time sync loop"""
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            loop.run_until_complete(self._realtime_sync_loop())
        finally:
            loop.close()

    async def get_module_state(self, module_name: str, include_version: bool = False) -> Union[Dict[str, Any], Tuple[Dict[str, Any], int]]:
        """Get a module's current state and optionally its version"""
        if module_name not in self.module_states:
            await self.register_module(module_name)
            
        if include_version:
            return self.module_states[module_name].copy(), self.state_versions[module_name]
        return self.module_states[module_name].copy()

# For backwards compatibility
_memory_sharing_instance = None

def get_memory_sharing_system(config: Optional[Dict[str, Any]] = None) -> MemorySharingSystem:
    """Get the singleton MemorySharingSystem instance"""
    global _memory_sharing_instance
    if _memory_sharing_instance is None:
        _memory_sharing_instance = MemorySharingSystem(config)
    return _memory_sharing_instance
