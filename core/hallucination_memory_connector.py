"""
NovaOps Hallucination Memory Connector
Bridges the hallucination detection system with the memory sharing system
for improved cross-module learning and hallucination prevention
"""

import logging
import asyncio
from typing import Dict, List, Optional, Any, Union, Set
from datetime import datetime, timedelta
import json

from core.hallucination_manager import (
    HallucinationType,
    ConfidenceLevel,
    DetectionMethod,
    HallucinationRecord,
    HallucinationDetector
)
from core.memory_sharing import (
    MemorySharingSystem,
    MemorySource, 
    MemoryPriority,
    MemoryVisibility
)

# Configure logging
logger = logging.getLogger('novaops.hallucination_memory_connector')

# Memory tags for hallucination records
HALLUCINATION_TAG = "hallucination"
HALLUCINATION_TYPE_TAG_PREFIX = "hallucination_type:"
DETECTION_METHOD_TAG_PREFIX = "detection_method:"
CONFIDENCE_TAG_PREFIX = "confidence:"
REVIEWED_TAG = "reviewed"
MODEL_TAG_PREFIX = "model:"


class HallucinationMemoryConnector:
    """
    Connects the hallucination detection system with the memory sharing system
    to enable persistent storage, cross-module access, and collective learning
    from detected hallucinations
    """
    
    def __init__(self, 
                hallucination_detector: Optional[HallucinationDetector] = None,
                memory_system: Optional[MemorySharingSystem] = None):
        """Initialize the connector between hallucination detection and memory systems"""
        self.detector = hallucination_detector or get_hallucination_detector()
        self.memory = memory_system
        
        if not self.memory:
            logger.warning("Memory sharing system not provided, connector will be limited")
        
        # Set of hallucination IDs that have already been added to memory
        # Prevents duplicate entries when synchronizing
        self.synchronized_hallucinations: Set[str] = set()
        
        # Configuration
        self.config = {
            "auto_sync_enabled": True,
            "sync_interval_seconds": 300,  # 5 minutes
            "ttl_seconds": {
                "high": 2592000,     # 30 days
                "medium": 1296000,   # 15 days
                "low": 604800,       # 7 days
                "very_low": 259200   # 3 days
            },
            "memory_priority_mapping": {
                "high": MemoryPriority.HIGH,
                "medium": MemoryPriority.MEDIUM,
                "low": MemoryPriority.LOW,
                "very_low": MemoryPriority.LOW
            },
            "memory_key_prefix": "hallucination:"
        }
        
        # Start auto-sync if enabled
        if self.memory and self.config["auto_sync_enabled"]:
            self._start_auto_sync()
    
    def _start_auto_sync(self) -> None:
        """Start automatic synchronization between systems"""
        if asyncio.get_event_loop().is_running():
            asyncio.create_task(self._auto_sync_loop())
        else:
            import threading
            self.sync_thread = threading.Thread(
                target=self._thread_auto_sync_loop, 
                daemon=True
            )
            self.sync_thread.start()
            logger.info("Started hallucination memory synchronization thread")
    
    async def _auto_sync_loop(self) -> None:
        """Asynchronous auto-sync loop"""
        interval = self.config["sync_interval_seconds"]
        while True:
            try:
                await self.synchronize()
                await asyncio.sleep(interval)
            except Exception as e:
                logger.error(f"Error in hallucination memory sync: {e}")
                await asyncio.sleep(interval)
    
    def _thread_auto_sync_loop(self) -> None:
        """Threaded auto-sync loop"""
        import time
        interval = self.config["sync_interval_seconds"]
        while True:
            try:
                self.synchronize_blocking()
                time.sleep(interval)
            except Exception as e:
                logger.error(f"Error in hallucination memory sync thread: {e}")
                time.sleep(interval)
    
    async def synchronize(self) -> int:
        """
        Synchronize hallucination records with the memory system
        Returns the number of new records synchronized
        """
        if not self.memory:
            return 0
        
        # Get all hallucination records that haven't been synchronized yet
        new_records = [r for r in self.detector.records if r.id not in self.synchronized_hallucinations]
        sync_count = 0
        
        for record in new_records:
            try:
                # Store record in memory system
                self._store_record_in_memory(record)
                self.synchronized_hallucinations.add(record.id)
                sync_count += 1
            except Exception as e:
                logger.error(f"Failed to synchronize hallucination {record.id}: {e}")
        
        if sync_count > 0:
            logger.info(f"Synchronized {sync_count} hallucination records to memory")
        
        return sync_count
    
    def synchronize_blocking(self) -> int:
        """Blocking version of synchronize"""
        loop = asyncio.new_event_loop()
        try:
            return loop.run_until_complete(self.synchronize())
        finally:
            loop.close()
    
    def _store_record_in_memory(self, record: HallucinationRecord) -> str:
        """Store a hallucination record in the memory system"""
        if not self.memory:
            raise RuntimeError("Memory system not available")
        
        # Generate a unique key for this hallucination
        key = f"{self.config['memory_key_prefix']}{record.id}"
        
        # Create tags for better searching/filtering
        tags = [
            HALLUCINATION_TAG,
            f"{HALLUCINATION_TYPE_TAG_PREFIX}{record.hallucination_type.value}",
            f"{DETECTION_METHOD_TAG_PREFIX}{record.detection_method.value}",
            f"{CONFIDENCE_TAG_PREFIX}{record.confidence.value}"
        ]
        
        # Add model tag if available
        if record.model_id:
            tags.append(f"{MODEL_TAG_PREFIX}{record.model_id}")
        
        # Add reviewed tag if appropriate
        if record.reviewed:
            tags.append(REVIEWED_TAG)
        
        # Map confidence level to memory priority and TTL
        confidence_value = record.confidence.value
        priority = self.config["memory_priority_mapping"].get(
            confidence_value, 
            MemoryPriority.MEDIUM
        )
        
        ttl = self.config["ttl_seconds"].get(confidence_value)
        
        # Store original content with hallucination
        metadata = {
            "original_content": record.content,
            "hallucination_type": record.hallucination_type.value,
            "detection_method": record.detection_method.value,
            "confidence": record.confidence.value,
            "timestamp": record.timestamp,
            "reviewed": record.reviewed
        }
        
        if record.corrected_content:
            metadata["corrected_content"] = record.corrected_content
        
        if record.evidence:
            metadata["evidence"] = record.evidence
            
        if record.model_id:
            metadata["model_id"] = record.model_id
            
        if record.context_id:
            metadata["context_id"] = record.context_id
            
        if record.review_notes:
            metadata["review_notes"] = record.review_notes
        
        # Store in memory system
        memory_id = self.memory.store(
            key=key,
            value=record.to_dict(),  # Store the full serialized record
            source=MemorySource.SYSTEM,
            priority=priority,
            visibility=MemoryVisibility.INTERNAL,
            tags=tags,
            ttl_seconds=ttl,
            metadata=metadata
        )
        
        return memory_id
    
    def get_hallucination_patterns(self) -> Dict[str, Any]:
        """
        Get patterns of hallucinations from memory to help prevent future issues
        Returns statistics and common patterns found in hallucination records
        """
        if not self.memory:
            return {}
            
        # Find all hallucination entries
        entries = self.memory.find_by_tag(HALLUCINATION_TAG)
        if not entries:
            return {"total": 0, "patterns": {}}
            
        # Extract records for analysis
        records = []
        for value in entries.values():
            try:
                if isinstance(value, dict):
                    records.append(value)
            except:
                continue
                
        # Group by type and extract patterns
        patterns = {}
        by_type = {}
        
        for record in records:
            hall_type = record.get("hallucination_type")
            if hall_type not in by_type:
                by_type[hall_type] = []
                
            by_type[hall_type].append(record)
            
        # Find patterns in each type
        for hall_type, type_records in by_type.items():
            patterns[hall_type] = self._extract_patterns(type_records)
        
        return {
            "total": len(records),
            "patterns": patterns
        }
    
    def _extract_patterns(self, records: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Extract common patterns from hallucination records"""
        # Extract all content samples
        content_samples = [r.get("content", "") for r in records if r.get("content")]
        
        # Extract common words/phrases
        # This is a simplified approach - in a real implementation,
        # you might use more sophisticated NLP techniques
        common_phrases = {}
        for sample in content_samples:
            words = sample.lower().split()
            for i in range(len(words) - 1):
                phrase = f"{words[i]} {words[i+1]}"
                common_phrases[phrase] = common_phrases.get(phrase, 0) + 1
        
        # Keep only phrases that appear multiple times
        common_phrases = {k: v for k, v in common_phrases.items() if v > 1}
        
        # Sort by frequency
        sorted_phrases = sorted(
            common_phrases.items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        return {
            "sample_count": len(content_samples),
            "common_phrases": dict(sorted_phrases[:10]),
            "evidence_types": self._count_evidence_types(records)
        }
    
    def _count_evidence_types(self, records: List[Dict[str, Any]]) -> Dict[str, int]:
        """Count the types of evidence used in hallucination detection"""
        evidence_types = {}
        
        for record in records:
            evidence = record.get("evidence", {})
            for key in evidence.keys():
                evidence_types[key] = evidence_types.get(key, 0) + 1
                
        return evidence_types
    
    async def retrieve_similar_hallucinations(self, 
                                        content: str, 
                                        limit: int = 5) -> List[Dict[str, Any]]:
        """Find similar hallucinations in memory based on content"""
        if not self.memory:
            return []
            
        # Search for similar hallucinations
        results = self.memory.search(content, tags=[HALLUCINATION_TAG], limit=limit)
        
        # Convert results to list of hallucination records
        similar_hallucinations = []
        for key, value in results.items():
            if isinstance(value, dict):
                similar_hallucinations.append(value)
                
        return similar_hallucinations
    
    def register_hallucination_callback(self, callback: callable) -> None:
        """
        Register a callback function to be called when new hallucinations are detected
        The callback will receive the hallucination record as a parameter
        """
        if not self.memory:
            logger.warning("Memory system not available, callback registration failed")
            return
            
        # Create a wrapper function that processes hallucination events
        def hallucination_event_handler(event: str, data: Dict[str, Any]):
            if event != "create":
                return
                
            key = data.get("key", "")
            if not key.startswith(self.config["memory_key_prefix"]):
                return
                
            try:
                # This is a hallucination record, call the user callback
                callback(data.get("value"))
            except Exception as e:
                logger.error(f"Error in hallucination callback: {e}")
        
        # Register with memory system events
        self.memory.register_listener("create", hallucination_event_handler)
    
    async def update_hallucination_review(self, 
                                    record_id: str, 
                                    reviewed: bool = True,
                                    notes: Optional[str] = None) -> bool:
        """
        Update a hallucination record's review status in both systems
        Returns True if the update was successful
        """
        success = self.detector.mark_reviewed(record_id, notes)
        
        if not self.memory:
            return success
            
        # Also update in memory
        key = f"{self.config['memory_key_prefix']}{record_id}"
        if self.memory.exists(key):
            # Update metadata
            metadata = self.memory.get_metadata(key) or {}
            metadata["reviewed"] = reviewed
            if notes:
                metadata["review_notes"] = notes
                
            self.memory.update_metadata(key, metadata)
            
            # Add reviewed tag if needed
            if reviewed and not self.memory.get_metadata(key).get("has_reviewed_tag", False):
                self.memory.add_tag(key, REVIEWED_TAG)
                metadata = self.memory.get_metadata(key) or {}
                metadata["has_reviewed_tag"] = True
                self.memory.update_metadata(key, metadata)
                
            return True
            
        return success

# Singleton instance
_hallucination_memory_connector = None

def get_hallucination_memory_connector(
    hallucination_detector=None,
    memory_system=None
) -> HallucinationMemoryConnector:
    """Get the singleton HallucinationMemoryConnector instance"""
    global _hallucination_memory_connector
    
    if _hallucination_memory_connector is None:
        _hallucination_memory_connector = HallucinationMemoryConnector(
            hallucination_detector=hallucination_detector,
            memory_system=memory_system
        )
        
    return _hallucination_memory_connector
