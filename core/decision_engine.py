"""
NovaOps Decision Engine
Handles autonomous decision making and action execution
"""

import logging
import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Union, Tuple
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
import json
import aiofiles
from collections import deque

from core.llm import get_llm_interface
from core.memory import get_memory_system
from core.hallucination_manager import get_hallucination_manager
from core.diagnostics_engine import get_diagnostics_engine

logger = logging.getLogger('novaops.decision_engine')

class DecisionError(Exception):
    """Base exception for decision engine errors"""
    pass

class DecisionTimeoutError(DecisionError):
    """Raised when a decision operation times out"""
    pass

class ComponentInitError(DecisionError):
    """Raised when component initialization fails"""
    pass

class CircuitBreakerError(DecisionError):
    """Raised when circuit breaker is open"""
    pass

class DecisionType(Enum):
    OPERATIONAL = "operational"  # Day-to-day operations
    TACTICAL = "tactical"        # Short-term strategy
    STRATEGIC = "strategic"      # Long-term strategy
    EMERGENCY = "emergency"      # Critical/urgent decisions
    ETHICAL = "ethical"         # Ethics and compliance

class ConfidenceLevel(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    VERY_HIGH = "very_high"

@dataclass
class Decision:
    """A decision made by the engine"""
    id: str
    timestamp: datetime
    type: DecisionType
    context: Dict[str, Any]
    options: List[Dict[str, Any]]
    selected_option: Dict[str, Any]
    confidence: ConfidenceLevel
    reasoning: str
    impact_analysis: Dict[str, Any]
    executed: bool = False
    execution_result: Optional[Dict[str, Any]] = None

class CircuitBreaker:
    """Circuit breaker for decision operations"""
    def __init__(self, failure_threshold: int = 5, reset_timeout: int = 300):
        self.failure_threshold = failure_threshold
        self.reset_timeout = reset_timeout
        self.failures = deque(maxlen=failure_threshold)
        self.last_failure_time = None
        self.is_open = False
    
    def record_failure(self):
        """Record a failure and check if circuit should open"""
        now = datetime.now()
        self.failures.append(now)
        self.last_failure_time = now
        
        if len(self.failures) >= self.failure_threshold:
            self.is_open = True
    
    def record_success(self):
        """Record a success and potentially close circuit"""
        self.failures.clear()
        self.is_open = False
    
    def can_execute(self) -> bool:
        """Check if operation can execute"""
        if not self.is_open:
            return True
            
        # Check if enough time has passed to try again
        if self.last_failure_time and \
           (datetime.now() - self.last_failure_time).total_seconds() >= self.reset_timeout:
            self.is_open = False
            return True
            
        return False

class DecisionEngine:
    """Autonomous decision making engine"""
    
    def __init__(self):
        """Initialize decision engine"""
        self.llm = None
        self.memory = None
        self.hallucination_manager = None
        self.diagnostics = None
        
        # Decision storage
        self.decisions_dir = Path("data/decisions")
        self.decisions_dir.mkdir(parents=True, exist_ok=True)
        
        # Decision cache
        self.recent_decisions: List[Decision] = []
        self.max_cache_size = 1000
        
        # Circuit breakers
        self.decision_breaker = CircuitBreaker(failure_threshold=5, reset_timeout=300)
        self.execution_breaker = CircuitBreaker(failure_threshold=3, reset_timeout=600)
        
        # Component initialization lock
        self._init_lock = asyncio.Lock()
        self._initialized = False
        
        # Initialize components
        asyncio.create_task(self._init_components())
        logger.info("Decision Engine initialized")
    
    async def _init_components(self):
        """Initialize required components with fallbacks"""
        async with self._init_lock:
            if self._initialized:
                return
                
            try:
                # Initialize LLM with timeout
                try:
                    async with asyncio.timeout(30):
                        self.llm = await get_llm_interface()
                except asyncio.TimeoutError:
                    logger.error("LLM initialization timed out")
                    self.llm = None
                
                # Initialize memory system with timeout
                try:
                    async with asyncio.timeout(30):
                        self.memory = await get_memory_system()
                        # Register with memory system for synchronization
                        if self.memory:
                            await self.memory.register_module('decision_engine')
                except asyncio.TimeoutError:
                    logger.error("Memory system initialization timed out")
                    self.memory = None
                
                # Initialize hallucination manager with timeout
                try:
                    async with asyncio.timeout(30):
                        self.hallucination_manager = await get_hallucination_manager()
                except asyncio.TimeoutError:
                    logger.error("Hallucination manager initialization timed out")
                    self.hallucination_manager = None
                
                # Initialize diagnostics with timeout
                try:
                    async with asyncio.timeout(30):
                        self.diagnostics = await get_diagnostics_engine()
                except asyncio.TimeoutError:
                    logger.error("Diagnostics initialization timed out")
                    self.diagnostics = None
                
                # Check if we have minimum required components
                if not self.llm or not self.memory:
                    raise ComponentInitError("Failed to initialize critical components")
                
                self._initialized = True
                logger.info("Decision engine components initialized successfully")
                
            except Exception as e:
                logger.error(f"Failed to initialize components: {e}")
                raise ComponentInitError(f"Component initialization failed: {e}")
    
    async def _ensure_initialized(self):
        """Ensure components are initialized"""
        if not self._initialized:
            await self._init_components()
    
    async def make_decision(
        self,
        context: Dict[str, Any],
        decision_type: DecisionType,
        options: Optional[List[Dict[str, Any]]] = None,
        constraints: Optional[Dict[str, Any]] = None,
        timeout: Optional[float] = 60.0
    ) -> Decision:
        """Make a decision based on context and options"""
        # Check circuit breaker
        if not self.decision_breaker.can_execute():
            raise CircuitBreakerError("Decision circuit breaker is open")
        
        try:
            # Ensure initialization
            await self._ensure_initialized()
            
            async with asyncio.timeout(timeout):
                # Generate options if not provided
                if not options:
                    options = await self._generate_options(context, decision_type)
                
                # Apply constraints
                if constraints:
                    options = await self._apply_constraints(options, constraints)
                
                # Analyze options
                analysis = await self._analyze_options(options, context, decision_type)
                
                # Select best option
                selected, confidence, reasoning = await self._select_option(
                    options,
                    analysis,
                    context,
                    decision_type
                )
                
                # Create decision
                decision = Decision(
                    id=f"decision_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(self.recent_decisions)}",
                    timestamp=datetime.now(),
                    type=decision_type,
                    context=context,
                    options=options,
                    selected_option=selected,
                    confidence=confidence,
                    reasoning=reasoning,
                    impact_analysis=analysis,
                    executed=False
                )
                
                # Store decision
                await self._store_decision(decision)
                
                # Add to cache
                self.recent_decisions.append(decision)
                if len(self.recent_decisions) > self.max_cache_size:
                    self.recent_decisions.pop(0)
                
                # Record success
                self.decision_breaker.record_success()
                
                return decision
                
        except asyncio.TimeoutError:
            self.decision_breaker.record_failure()
            raise DecisionTimeoutError(f"Decision making timed out after {timeout} seconds")
        except Exception as e:
            self.decision_breaker.record_failure()
            logger.error(f"Error making decision: {e}")
            raise DecisionError(f"Decision making failed: {e}")
    
    async def execute_decision(
        self,
        decision: Decision,
        execution_context: Optional[Dict[str, Any]] = None,
        timeout: Optional[float] = 120.0
    ) -> bool:
        """Execute a decision"""
        # Check circuit breaker
        if not self.execution_breaker.can_execute():
            raise CircuitBreakerError("Execution circuit breaker is open")
        
        try:
            if decision.executed:
                logger.warning(f"Decision {decision.id} already executed")
                return False
            
            async with asyncio.timeout(timeout):
                # Verify decision hasn't been hallucinated
                if self.hallucination_manager:
                    hallucination_check = await self.hallucination_manager.check_content(
                        content=decision.reasoning,
                        context={
                            'type': 'decision_execution',
                            'decision_id': decision.id,
                            'decision_type': decision.type.value
                        }
                    )
                    
                    if hallucination_check.detected:
                        logger.error(f"Decision {decision.id} failed hallucination check")
                        return False
                
                # Execute the decision
                execution_result = await self._execute_action(
                    decision.selected_option,
                    execution_context or {}
                )
                
                # Update decision
                decision.executed = True
                decision.execution_result = execution_result
                
                # Store updated decision
                await self._store_decision(decision)
                
                # Record success
                self.execution_breaker.record_success()
                
                return True
                
        except asyncio.TimeoutError:
            self.execution_breaker.record_failure()
            raise DecisionTimeoutError(f"Decision execution timed out after {timeout} seconds")
        except Exception as e:
            self.execution_breaker.record_failure()
            logger.error(f"Error executing decision {decision.id}: {e}")
            return False
    
    async def _generate_options(
        self,
        context: Dict[str, Any],
        decision_type: DecisionType
    ) -> List[Dict[str, Any]]:
        """Generate possible options for a decision"""
        try:
            # Get relevant memory context
            memory_context = await self.memory.search_relevant(
                query=str(context),
                limit=5
            )
            
            # Generate options using LLM
            prompt = self._create_options_prompt(context, decision_type, memory_context)
            response = await self.llm.generate_with_fallback(
                prompt=prompt,
                context={
                    'type': 'decision_options',
                    'decision_type': decision_type.value,
                    'memory_context': memory_context
                }
            )
            
            # Parse options from response
            options = self._parse_options(response)
            
            return options
            
        except Exception as e:
            logger.error(f"Error generating options: {e}")
            return []
    
    async def _analyze_options(
        self,
        options: List[Dict[str, Any]],
        context: Dict[str, Any],
        decision_type: DecisionType
    ) -> Dict[str, Any]:
        """Analyze decision options using historical data and memory"""
        try:
            analysis = {}
            
            # Get relevant historical decisions from memory
            if self.memory:
                historical_decisions = await self.memory.search(
                    f"type:{decision_type.value}",
                    limit=10,
                    sort_by="timestamp",
                    descending=True
                )
                
                # Analyze patterns in successful decisions
                successful_patterns = self._extract_success_patterns(historical_decisions)
                
                # Score options based on historical patterns
                for option in options:
                    option_score = self._score_option_against_patterns(option, successful_patterns)
                    analysis[option['id']] = {
                        'historical_score': option_score,
                        'similar_decisions': [
                            d['id'] for d in historical_decisions 
                            if self._calculate_similarity(option, d['selected_option']) > 0.7
                        ]
                    }
            
            # Enhance analysis with current context
            for option in options:
                analysis[option['id']].update({
                    'impact_score': self._analyze_impact(option, context),
                    'risk_score': self._analyze_risk(option, context),
                    'alignment_score': self._analyze_strategic_alignment(option, context)
                })
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error analyzing options: {e}")
            return {}
    
    async def _select_option(
        self,
        options: List[Dict[str, Any]],
        analysis: Dict[str, Any],
        context: Dict[str, Any],
        decision_type: DecisionType
    ) -> Tuple[Dict[str, Any], ConfidenceLevel, str]:
        """Select the best option based on analysis"""
        try:
            # Sort options by score
            sorted_options = sorted(
                options,
                key=lambda x: analysis[x['id']]['score'],
                reverse=True
            )
            
            # Get top option
            selected = sorted_options[0]
            
            # Determine confidence
            score = analysis[selected['id']]['score']
            confidence = self._score_to_confidence(score)
            
            # Generate reasoning
            reasoning = await self._generate_reasoning(
                selected,
                analysis[selected['id']],
                context,
                decision_type
            )
            
            return selected, confidence, reasoning
            
        except Exception as e:
            logger.error(f"Error selecting option: {e}")
            raise
    
    async def _store_decision(self, decision: Decision) -> None:
        """Store a decision and update memory system"""
        try:
            # Convert to dict
            decision_data = {
                'id': decision.id,
                'timestamp': decision.timestamp.isoformat(),
                'type': decision.type.value,
                'context': decision.context,
                'options': decision.options,
                'selected_option': decision.selected_option,
                'confidence': decision.confidence.value,
                'reasoning': decision.reasoning,
                'impact_analysis': decision.impact_analysis,
                'executed': decision.executed,
                'execution_result': decision.execution_result
            }
            
            # Save to file
            decision_file = self.decisions_dir / f"{decision.id}.json"
            async with aiofiles.open(decision_file, 'w') as f:
                await f.write(json.dumps(decision_data, indent=2))
            
            # Store in memory system for cross-module access
            if self.memory:
                memory_key = f"decision:{decision.id}"
                await self.memory.store(
                    key=memory_key,
                    value=decision_data,
                    source="decision_engine",
                    priority="high" if decision.confidence in [ConfidenceLevel.HIGH, ConfidenceLevel.VERY_HIGH] else "medium",
                    tags=["decision", f"type:{decision.type.value}", f"confidence:{decision.confidence.value}"],
                    metadata={
                        "decision_type": decision.type.value,
                        "confidence": decision.confidence.value,
                        "executed": decision.executed
                    }
                )
                
                # Update module state in memory system
                await self.memory.update_module_state('decision_engine', {
                    'last_decision': decision.id,
                    'last_decision_time': decision.timestamp.isoformat(),
                    'recent_decisions': [d.id for d in self.recent_decisions[-5:]],
                    'decision_stats': {
                        'total': len(self.recent_decisions),
                        'executed': sum(1 for d in self.recent_decisions if d.executed),
                        'high_confidence': sum(1 for d in self.recent_decisions 
                                            if d.confidence in [ConfidenceLevel.HIGH, ConfidenceLevel.VERY_HIGH])
                    }
                })
            
        except Exception as e:
            logger.error(f"Error storing decision: {e}")
            raise DecisionError(f"Failed to store decision: {e}")
    
    def _score_to_confidence(self, score: float) -> ConfidenceLevel:
        """Convert score to confidence level"""
        if score >= 0.9:
            return ConfidenceLevel.VERY_HIGH
        elif score >= 0.7:
            return ConfidenceLevel.HIGH
        elif score >= 0.5:
            return ConfidenceLevel.MEDIUM
        else:
            return ConfidenceLevel.LOW
    
    def _calculate_score(
        self,
        impact: Dict[str, Any],
        feasibility: Dict[str, Any],
        risks: List[Dict[str, Any]]
    ) -> float:
        """Calculate overall score for an option"""
        try:
            # Impact score (0-1)
            impact_score = impact.get('score', 0)
            
            # Feasibility score (0-1)
            feasibility_score = feasibility.get('score', 0)
            
            # Risk score (0-1, lower is better)
            risk_scores = [r.get('severity', 0) for r in risks]
            avg_risk = sum(risk_scores) / len(risk_scores) if risk_scores else 0
            risk_score = 1 - avg_risk
            
            # Weighted average
            return (
                impact_score * 0.4 +
                feasibility_score * 0.4 +
                risk_score * 0.2
            )
            
        except Exception as e:
            logger.error(f"Error calculating score: {e}")
            return 0.0

    def _extract_success_patterns(self, historical_decisions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Extract patterns from successful historical decisions"""
        patterns = {}
        
        for decision in historical_decisions:
            if decision.get('execution_result', {}).get('success', False):
                option = decision['selected_option']
                
                # Extract key features
                features = self._extract_option_features(option)
                
                # Update pattern frequencies
                for feature, value in features.items():
                    if feature not in patterns:
                        patterns[feature] = {'values': {}, 'total': 0}
                    
                    if value not in patterns[feature]['values']:
                        patterns[feature]['values'][value] = 0
                    
                    patterns[feature]['values'][value] += 1
                    patterns[feature]['total'] += 1
        
        return patterns

    def _score_option_against_patterns(
        self,
        option: Dict[str, Any],
        patterns: Dict[str, Any]
    ) -> float:
        """Score an option based on historical success patterns"""
        if not patterns:
            return 0.5
            
        features = self._extract_option_features(option)
        feature_scores = []
        
        for feature, value in features.items():
            if feature in patterns:
                pattern = patterns[feature]
                if value in pattern['values']:
                    # Calculate how often this value led to success
                    score = pattern['values'][value] / pattern['total']
                    feature_scores.append(score)
        
        return sum(feature_scores) / len(feature_scores) if feature_scores else 0.5

    def _extract_option_features(self, option: Dict[str, Any]) -> Dict[str, Any]:
        """Extract key features from a decision option"""
        features = {}
        
        # Extract basic features
        features['action_type'] = option.get('action_type')
        features['resource_impact'] = option.get('resource_impact', 'low')
        features['time_horizon'] = option.get('time_horizon', 'short_term')
        
        # Extract any custom features
        for key, value in option.items():
            if key not in ['id', 'description', 'action_type', 'resource_impact', 'time_horizon']:
                features[f"custom_{key}"] = value
        
        return features

    def _calculate_similarity(self, option1: Dict[str, Any], option2: Dict[str, Any]) -> float:
        """Calculate similarity between two options"""
        features1 = self._extract_option_features(option1)
        features2 = self._extract_option_features(option2)
        
        # Count matching features
        matches = sum(1 for k in features1 if k in features2 and features1[k] == features2[k])
        total = len(set(features1.keys()) | set(features2.keys()))
        
        return matches / total if total > 0 else 0

# Singleton instance
_decision_engine = None
_instance_lock = asyncio.Lock()

async def get_decision_engine() -> DecisionEngine:
    """Get or create decision engine instance"""
    global _decision_engine
    
    async with _instance_lock:
        if _decision_engine is None:
            _decision_engine = DecisionEngine()
            await _decision_engine._init_components()
        return _decision_engine 