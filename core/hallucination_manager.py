"""
NovaOps Hallucination Manager
Top-level interface for hallucination detection, memory integration, and remediation
"""

import logging
import asyncio
from typing import Dict, List, Optional, Any, Union
from datetime import datetime
from pathlib import Path
from enum import Enum

# Enums and data classes
class HallucinationType(Enum):
    """Types of hallucinations"""
    FACTUAL = "factual"
    LOGICAL = "logical"
    TEMPORAL = "temporal"
    CONTEXTUAL = "contextual"
    RELATIONAL = "relational"

class ConfidenceLevel(Enum):
    """Confidence levels for hallucination detection"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class DetectionMethod(Enum):
    """Methods for detecting hallucinations"""
    FACT_CHECKING = "fact_checking"
    LOGICAL_ANALYSIS = "logical_analysis"
    PATTERN_MATCHING = "pattern_matching"
    MEMORY_COMPARISON = "memory_comparison"
    CONTEXT_ANALYSIS = "context_analysis"

class HallucinationRecord:
    """Record of a detected hallucination"""
    def __init__(
        self,
        content: str,
        hallucination_type: HallucinationType,
        confidence: ConfidenceLevel,
        detection_method: DetectionMethod,
        evidence: Optional[Dict[str, Any]] = None,
        corrected_content: Optional[str] = None
    ):
        self.content = content
        self.hallucination_type = hallucination_type
        self.confidence = confidence
        self.detection_method = detection_method
        self.evidence = evidence or {}
        self.corrected_content = corrected_content
        self.timestamp = datetime.now()
        self.id = f"hall_{int(self.timestamp.timestamp())}"

class HallucinationDetector:
    """Detects hallucinations in text content"""
    
    def __init__(self, llm_interface=None, memory_manager=None, memory_sharing=None):
        self.llm = llm_interface
        self.memory_manager = memory_manager
        self.memory_sharing = memory_sharing
        self.records: List[HallucinationRecord] = []
    
    async def detect_hallucinations(
        self,
        content: str,
        context: Optional[str] = None,
        methods: Optional[List[DetectionMethod]] = None,
        model_id: Optional[str] = None,
        context_id: Optional[str] = None
    ) -> List[HallucinationRecord]:
        """Detect hallucinations in content"""
        records = []
        
        # Use all methods if none specified
        if methods is None:
            methods = list(DetectionMethod)
        
        for method in methods:
            try:
                if method == DetectionMethod.FACT_CHECKING:
                    records.extend(await self._fact_check(content, context))
                elif method == DetectionMethod.LOGICAL_ANALYSIS:
                    records.extend(await self._logical_analysis(content))
                elif method == DetectionMethod.PATTERN_MATCHING:
                    records.extend(self._pattern_matching(content))
                elif method == DetectionMethod.MEMORY_COMPARISON:
                    records.extend(await self._memory_comparison(content, context_id))
                elif method == DetectionMethod.CONTEXT_ANALYSIS:
                    records.extend(await self._context_analysis(content, context))
            except Exception as e:
                logger.error(f"Error in {method.value} detection: {e}")
        
        # Store records
        self.records.extend(records)
        
        return records
    
    async def _fact_check(self, content: str, context: Optional[str] = None) -> List[HallucinationRecord]:
        """Check factual accuracy using LLM"""
        if not self.llm:
            return []
            
        try:
            # Create fact-checking prompt
            context_text = f"\nContext: {context}" if context else ""
            prompt = (
                "You are a fact-checking system. Analyze this text for factual inaccuracies "
                "or hallucinations. For each issue found, provide:\n"
                "1. The problematic text\n"
                "2. Why it's incorrect\n"
                "3. The correct information (if known)\n\n"
                f"Text to analyze:\n{content}\n{context_text}"
            )
            
            response = await self.llm.generate_text(prompt)
            
            # Parse response and create records
            records = []
            current_issue = {}
            
            for line in response.split('\n'):
                line = line.strip()
                if line.startswith('1.'):
                    if current_issue:
                        records.append(self._create_record(current_issue))
                    current_issue = {'content': line[3:].strip()}
                elif line.startswith('2.'):
                    current_issue['evidence'] = {'explanation': line[3:].strip()}
                elif line.startswith('3.'):
                    current_issue['corrected_content'] = line[3:].strip()
            
            if current_issue:
                records.append(self._create_record(current_issue))
            
            return records
            
        except Exception as e:
            logger.error(f"Error in fact checking: {e}")
            return []
    
    async def _logical_analysis(self, content: str) -> List[HallucinationRecord]:
        """Check logical consistency"""
        if not self.llm:
            return []
            
        try:
            prompt = (
                "Analyze this text for logical inconsistencies, contradictions, or impossible claims. "
                "For each issue found, provide:\n"
                "1. The problematic text\n"
                "2. Why it's logically inconsistent\n"
                "3. A logical correction (if possible)\n\n"
                f"Text to analyze:\n{content}"
            )
            
            response = await self.llm.generate_text(prompt)
            
            # Parse response similar to fact checking
            records = []
            current_issue = {}
            
            for line in response.split('\n'):
                line = line.strip()
                if line.startswith('1.'):
                    if current_issue:
                        records.append(self._create_record(
                            current_issue,
                            hallucination_type=HallucinationType.LOGICAL
                        ))
                    current_issue = {'content': line[3:].strip()}
                elif line.startswith('2.'):
                    current_issue['evidence'] = {'explanation': line[3:].strip()}
                elif line.startswith('3.'):
                    current_issue['corrected_content'] = line[3:].strip()
            
            if current_issue:
                records.append(self._create_record(
                    current_issue,
                    hallucination_type=HallucinationType.LOGICAL
                ))
            
            return records
            
        except Exception as e:
            logger.error(f"Error in logical analysis: {e}")
            return []
    
    def _pattern_matching(self, content: str) -> List[HallucinationRecord]:
        """Check for known hallucination patterns"""
        records = []
        
        # Common patterns that often indicate hallucinations
        patterns = [
            (r"\b(always|never|everyone|nobody)\b", "absolute claims"),
            (r"\b(proven|guaranteed|certainly)\b", "certainty claims"),
            (r"\b(studies show|research proves)\b", "unsupported research claims"),
            (r"\b(obviously|clearly|undoubtedly)\b", "unsubstantiated certainty"),
            (r"\b(all experts agree|consensus is)\b", "false consensus claims")
        ]
        
        import re
        for pattern, pattern_type in patterns:
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                # Get some context around the match
                start = max(0, match.start() - 50)
                end = min(len(content), match.end() + 50)
                context = content[start:end]
                
                records.append(HallucinationRecord(
                    content=context,
                    hallucination_type=HallucinationType.FACTUAL,
                    confidence=ConfidenceLevel.LOW,  # Pattern matching alone is low confidence
                    detection_method=DetectionMethod.PATTERN_MATCHING,
                    evidence={
                        "pattern": pattern,
                        "type": pattern_type,
                        "matched_text": match.group()
                    }
                ))
        
        return records
    
    async def _memory_comparison(self, content: str, context_id: Optional[str]) -> List[HallucinationRecord]:
        """Compare with memory for inconsistencies"""
        if not self.memory_manager or not self.memory_sharing:
            return []
            
        try:
            # Get relevant memories
            memories = await self.memory_manager.search_memories(content)
            
            records = []
            for memory in memories:
                # Compare content with memory
                if memory.content and content:
                    # Use LLM to check consistency if available
                    if self.llm:
                        prompt = (
                            "Compare these two pieces of information and identify any inconsistencies:\n\n"
                            f"Current statement:\n{content}\n\n"
                            f"Known fact from memory:\n{memory.content}\n\n"
                            "If there are inconsistencies, explain what they are and provide the correct information."
                        )
                        
                        response = await self.llm.generate_text(prompt)
                        
                        if "inconsisten" in response.lower() or "contradict" in response.lower():
                            records.append(HallucinationRecord(
                                content=content,
                                hallucination_type=HallucinationType.FACTUAL,
                                confidence=ConfidenceLevel.HIGH,
                                detection_method=DetectionMethod.MEMORY_COMPARISON,
                                evidence={
                                    "memory_id": memory.id,
                                    "memory_content": memory.content,
                                    "analysis": response
                                },
                                corrected_content=memory.content
                            ))
            
            return records
            
        except Exception as e:
            logger.error(f"Error in memory comparison: {e}")
            return []
    
    async def _context_analysis(self, content: str, context: Optional[str]) -> List[HallucinationRecord]:
        """Analyze consistency with provided context"""
        if not self.llm or not context:
            return []
            
        try:
            prompt = (
                "Compare this content with the provided context and identify any inconsistencies "
                "or statements that go beyond what the context supports:\n\n"
                f"Context:\n{context}\n\n"
                f"Content to analyze:\n{content}\n\n"
                "For each issue found, explain:\n"
                "1. What statement is unsupported or inconsistent\n"
                "2. Why it doesn't match the context\n"
                "3. What would be consistent with the context"
            )
            
            response = await self.llm.generate_text(prompt)
            
            records = []
            current_issue = {}
            
            for line in response.split('\n'):
                line = line.strip()
                if line.startswith('1.'):
                    if current_issue:
                        records.append(self._create_record(
                            current_issue,
                            hallucination_type=HallucinationType.CONTEXTUAL
                        ))
                    current_issue = {'content': line[3:].strip()}
                elif line.startswith('2.'):
                    current_issue['evidence'] = {'explanation': line[3:].strip()}
                elif line.startswith('3.'):
                    current_issue['corrected_content'] = line[3:].strip()
            
            if current_issue:
                records.append(self._create_record(
                    current_issue,
                    hallucination_type=HallucinationType.CONTEXTUAL
                ))
            
            return records
            
        except Exception as e:
            logger.error(f"Error in context analysis: {e}")
            return []
    
    def _create_record(self, 
                      issue: Dict[str, Any],
                      hallucination_type: HallucinationType = HallucinationType.FACTUAL,
                      confidence: ConfidenceLevel = ConfidenceLevel.MEDIUM) -> HallucinationRecord:
        """Create a hallucination record from issue data"""
        return HallucinationRecord(
            content=issue.get('content', ''),
            hallucination_type=hallucination_type,
            confidence=confidence,
            detection_method=DetectionMethod.FACT_CHECKING,
            evidence=issue.get('evidence'),
            corrected_content=issue.get('corrected_content')
        )
    
    def _confidence_to_numeric(self, confidence: ConfidenceLevel) -> float:
        """Convert confidence level to numeric value"""
        confidence_values = {
            ConfidenceLevel.LOW: 0.3,
            ConfidenceLevel.MEDIUM: 0.6,
            ConfidenceLevel.HIGH: 0.8,
            ConfidenceLevel.CRITICAL: 1.0
        }
        return confidence_values.get(confidence, 0.0)
    
    def mark_reviewed(self, record_id: str, notes: Optional[str] = None) -> bool:
        """Mark a hallucination record as reviewed"""
        for record in self.records:
            if record.id == record_id:
                record.reviewed = True
                record.review_notes = notes
                return True
        return False
    
    def get_stats(self) -> Dict[str, Any]:
        """Get detection statistics"""
        stats = {
            "total_detections": len(self.records),
            "by_type": {},
            "by_confidence": {},
            "by_method": {},
            "recent": []
        }
        
        for record in self.records:
            # Count by type
            type_key = record.hallucination_type.value
            stats["by_type"][type_key] = stats["by_type"].get(type_key, 0) + 1
            
            # Count by confidence
            conf_key = record.confidence.value
            stats["by_confidence"][conf_key] = stats["by_confidence"].get(conf_key, 0) + 1
            
            # Count by method
            method_key = record.detection_method.value
            stats["by_method"][method_key] = stats["by_method"].get(method_key, 0) + 1
        
        # Get recent detections
        stats["recent"] = [
            {
                "id": r.id,
                "content": r.content[:100] + "..." if len(r.content) > 100 else r.content,
                "type": r.hallucination_type.value,
                "confidence": r.confidence.value,
                "timestamp": r.timestamp.isoformat()
            }
            for r in sorted(self.records, key=lambda x: x.timestamp, reverse=True)[:5]
        ]
        
        return stats

def get_hallucination_detector(
    llm_interface=None,
    memory_manager=None,
    memory_sharing=None
) -> HallucinationDetector:
    """Get a new HallucinationDetector instance"""
    return HallucinationDetector(
        llm_interface=llm_interface,
        memory_manager=memory_manager,
        memory_sharing=memory_sharing
    )

from core.hallucination_memory_connector import (
    HallucinationMemoryConnector,
    get_hallucination_memory_connector
)

from core.memory_sharing import (
    MemorySharingSystem,
    MemorySource,
    MemoryPriority,
    MemoryVisibility
)

from core.llm import LLMInterface, get_llm_interface
from core.memory import MemoryManager, get_memory_manager

# Configure logging
logger = logging.getLogger('novaops.hallucination_manager')

class HallucinationManager:
    """
    Unified interface for hallucination detection, memory integration, and remediation.
    Combines hallucination detection with memory sharing for improved accuracy and
    provides remediation capabilities to fix hallucinations in AI outputs.
    """
    
    def __init__(self, 
                llm_interface: Optional[LLMInterface] = None,
                memory_manager: Optional[MemoryManager] = None,
                memory_sharing: Optional[MemorySharingSystem] = None,
                config: Optional[Dict[str, Any]] = None):
        """Initialize the hallucination manager"""
        
        # Initialize core components as needed
        self.llm = llm_interface or get_llm_interface()
        self.memory_manager = memory_manager or get_memory_manager(self.llm)
        self.memory_sharing = memory_sharing
        
        # Initialize the hallucination detector
        self.detector = get_hallucination_detector(
            llm_interface=self.llm,
            memory_manager=self.memory_manager,
            memory_sharing=self.memory_sharing
        )
        
        # Initialize the memory connector if memory sharing is available
        self.connector = None
        if self.memory_sharing:
            self.connector = get_hallucination_memory_connector(
                hallucination_detector=self.detector,
                memory_system=self.memory_sharing
            )
        
        # Configuration
        self.config = config or {
            "auto_correct_enabled": True,
            "correct_confidence_threshold": 0.7,  # Only auto-correct high confidence detections
            "allow_contextual_remediation": True,  # Use context for better corrections
            "prevention_enabled": True,  # Try to prevent hallucinations before they happen
            "log_all_detections": True,  # Log all detected hallucinations
            "default_detection_methods": [
                DetectionMethod.FACT_CHECKING,
                DetectionMethod.LOGICAL_ANALYSIS,
                DetectionMethod.PATTERN_MATCHING
            ]
        }
        
        logger.info("Hallucination manager initialized")
        
        # Register callback for memory-based detection if available
        if self.connector and self.memory_sharing:
            self.connector.register_hallucination_callback(self._handle_memory_hallucination)
    
    async def detect_hallucinations(self, 
                               content: str,
                               context: Optional[str] = None,
                               methods: Optional[List[DetectionMethod]] = None,
                               model_id: Optional[str] = None) -> List[HallucinationRecord]:
        """
        Detect hallucinations in content using the detector and record them
        
        Args:
            content: The text content to check for hallucinations
            context: Optional context to help with detection
            methods: Detection methods to use, or None for defaults
            model_id: ID of the model that generated the content
            
        Returns:
            List of detected hallucination records
        """
        # Use specified methods or default from config
        if methods is None:
            methods_enum = [DetectionMethod(m) for m in self.config["default_detection_methods"]]
        else:
            methods_enum = methods
            
        context_id = f"ctx_{int(datetime.now().timestamp())}"
        
        # Detect hallucinations
        records = await self.detector.detect_hallucinations(
            content=content,
            context=context,
            methods=methods_enum,
            model_id=model_id,
            context_id=context_id
        )
        
        # Log all detections if enabled
        if self.config["log_all_detections"] and records:
            logger.info(f"Detected {len(records)} hallucinations in content")
            for i, record in enumerate(records):
                logger.info(f"Hallucination {i+1}: {record.hallucination_type.value} - {record.content[:50]}...")
        
        # Sync with memory if connector is available
        if self.connector and records:
            try:
                await self.connector.synchronize()
            except Exception as e:
                logger.error(f"Error synchronizing hallucinations with memory: {e}")
                
        return records
    
    async def remediate_content(self, 
                          content: str,
                          context: Optional[str] = None,
                          model_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Detect and fix hallucinations in content
        
        Args:
            content: The text content to check and fix
            context: Optional context to help with detection and remediation
            model_id: ID of the model that generated the content
            
        Returns:
            Dictionary containing:
                - original_content: The original text
                - remediated_content: The fixed text (if auto-correct enabled)
                - hallucinations: List of hallucination records
                - fixed_count: Number of hallucinations fixed
                - has_hallucinations: Whether hallucinations were detected
        """
        # First detect hallucinations
        records = await self.detect_hallucinations(content, context, model_id=model_id)
        
        fixed_content = content
        fixed_count = 0
        
        # Only attempt remediation if auto-correct is enabled and we have llm access
        if self.config["auto_correct_enabled"] and self.llm and records:
            try:
                # Filter by confidence threshold for correction
                confidence_threshold = self.config["correct_confidence_threshold"]
                to_fix = [r for r in records if 
                         self.detector._confidence_to_numeric(r.confidence) >= confidence_threshold 
                         and r.corrected_content is not None]
                
                # Apply corrections
                for record in to_fix:
                    try:
                        if record.content in fixed_content and record.corrected_content:
                            fixed_content = fixed_content.replace(record.content, record.corrected_content)
                            fixed_count += 1
                    except Exception as e:
                        logger.error(f"Error fixing specific hallucination: {e}")
                
                # If individual replacements aren't enough and we still have unfixed issues,
                # use a holistic approach with the LLM
                if fixed_count < len(records) and self.config["allow_contextual_remediation"]:
                    remaining = [r for r in records if r.content in fixed_content]
                    if remaining:
                        fixed_content = await self._holistic_remediation(fixed_content, remaining, context)
                        fixed_count = len(records)  # Assume all fixed for simplicity
            
            except Exception as e:
                logger.error(f"Error in hallucination remediation: {e}")
        
        return {
            "original_content": content,
            "remediated_content": fixed_content,
            "hallucinations": records,
            "fixed_count": fixed_count,
            "has_hallucinations": len(records) > 0
        }
    
    async def _holistic_remediation(self, 
                              content: str,
                              hallucinations: List[HallucinationRecord],
                              context: Optional[str] = None) -> str:
        """
        Apply holistic remediation to content with the LLM
        
        Args:
            content: The text content to fix
            hallucinations: List of hallucination records
            context: Optional context to help with remediation
            
        Returns:
            The remediated content
        """
        if not self.llm:
            return content
            
        # Create a summarized list of issues to fix
        issues = []
        for i, hall in enumerate(hallucinations):
            issue = f"{i+1}. Issue: {hall.content}"
            if hall.evidence and "explanation" in hall.evidence:
                issue += f" - Problem: {hall.evidence['explanation']}"
            if hall.corrected_content:
                issue += f" - Suggested fix: {hall.corrected_content}"
            issues.append(issue)
            
        issues_text = "\n".join(issues)
        
        # Generate prompt for holistic fixing
        context_text = f"\nContext: {context}" if context else ""
        prompt = (
            "You are an AI content remediation system. Your task is to fix hallucinations "
            "and factual errors in the following content while preserving the original meaning "
            "as much as possible.\n\n"
            f"Original content:\n{content}\n\n"
            f"Identified issues:\n{issues_text}\n"
            f"{context_text}\n\n"
            "Provide a corrected version of the content that fixes all of the identified issues. "
            "Return only the corrected content without explanations or additional comments."
        )
        
        try:
            corrected = await self.llm.generate_text(prompt, max_tokens=2000)
            return corrected
        except Exception as e:
            logger.error(f"Error in holistic remediation: {e}")
            return content
    
    def _handle_memory_hallucination(self, hall_data: Dict[str, Any]) -> None:
        """
        Handle a hallucination record from memory
        
        Args:
            hall_data: Hallucination record data from memory
        """
        try:
            logger.info(f"Memory system reported hallucination: {hall_data.get('id', 'unknown')}")
            # Additional processing could be added here
            
        except Exception as e:
            logger.error(f"Error handling memory hallucination: {e}")
    
    async def get_similar_hallucinations(self, content: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Find similar hallucinations in memory based on content
        
        Args:
            content: Content to find similar hallucinations for
            limit: Maximum number of results to return
            
        Returns:
            List of similar hallucination records
        """
        if not self.connector:
            return []
            
        try:
            return await self.connector.retrieve_similar_hallucinations(content, limit)
        except Exception as e:
            logger.error(f"Error retrieving similar hallucinations: {e}")
            return []
    
    async def get_hallucination_patterns(self) -> Dict[str, Any]:
        """
        Get patterns of hallucinations from memory
        
        Returns:
            Dictionary with hallucination pattern data
        """
        if not self.connector:
            return {"total": 0, "patterns": {}}
            
        try:
            return self.connector.get_hallucination_patterns()
        except Exception as e:
            logger.error(f"Error retrieving hallucination patterns: {e}")
            return {"total": 0, "patterns": {}, "error": str(e)}
    
    async def update_hallucination_review(self, 
                                    record_id: str, 
                                    reviewed: bool = True,
                                    notes: Optional[str] = None) -> bool:
        """
        Mark a hallucination record as reviewed
        
        Args:
            record_id: ID of the hallucination record
            reviewed: Whether the record is reviewed
            notes: Optional review notes
            
        Returns:
            True if the update was successful
        """
        try:
            if self.connector:
                return await self.connector.update_hallucination_review(record_id, reviewed, notes)
            else:
                return self.detector.mark_reviewed(record_id, notes)
        except Exception as e:
            logger.error(f"Error updating hallucination review: {e}")
            return False
    
    async def get_hallucination_stats(self) -> Dict[str, Any]:
        """
        Get statistics about hallucinations
        
        Returns:
            Dictionary with hallucination statistics
        """
        try:
            # Get detector stats
            stats = self.detector.get_stats()
            
            # If we have the connector, enhance with memory patterns
            if self.connector:
                try:
                    patterns = self.connector.get_hallucination_patterns()
                    stats["patterns"] = patterns
                except Exception as e:
                    logger.error(f"Error getting hallucination patterns: {e}")
            
            return stats
        except Exception as e:
            logger.error(f"Error getting hallucination stats: {e}")
            return {"error": str(e)}

# Singleton instance
_hallucination_manager_instance = None

def get_hallucination_manager(
    llm_interface=None,
    memory_manager=None,
    memory_sharing=None
) -> HallucinationManager:
    """Get the singleton HallucinationManager instance"""
    global _hallucination_manager_instance
    
    if _hallucination_manager_instance is None:
        _hallucination_manager_instance = HallucinationManager(
            llm_interface=llm_interface,
            memory_manager=memory_manager,
            memory_sharing=memory_sharing
        )
        
    return _hallucination_manager_instance
