"""
NovaOps Decision Engine - Executive Intelligence & Autonomous Decision Making
Analyzes multi-module data to provide strategic recommendations and automated decisions
"""

import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple, Union
from dataclasses import dataclass, asdict, field
from enum import Enum
from pathlib import Path
import asyncio
from collections import defaultdict
import numpy as np

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('novaops.decision_engine')

class DecisionType(Enum):
    FINANCIAL = "financial"          # Budget, spending, investment decisions
    STRATEGIC = "strategic"          # Long-term planning, pivots
    OPERATIONAL = "operational"      # Day-to-day operations
    HIRING = "hiring"               # Team expansion decisions
    PRODUCT = "product"             # Feature prioritization, roadmap
    EMERGENCY = "emergency"         # Crisis response
    MARKETING = "marketing"         # Campaign, outreach decisions
    PARTNERSHIP = "partnership"     # Collaboration opportunities

class DecisionPriority(Enum):
    CRITICAL = "critical"           # Immediate action required
    HIGH = "high"                  # Important, time-sensitive
    MEDIUM = "medium"              # Important but not urgent
    LOW = "low"                    # Can be deferred

class DecisionConfidence(Enum):
    VERY_HIGH = "very_high"        # 90%+ confidence
    HIGH = "high"                  # 75-90% confidence
    MEDIUM = "medium"              # 50-75% confidence
    LOW = "low"                    # Below 50% confidence

@dataclass
class DecisionFactor:
    """Factor influencing a decision"""
    name: str
    value: Any
    weight: float = 1.0            # Importance weight
    source_module: str = ""
    confidence: float = 1.0        # Data confidence

@dataclass
class DecisionOption:
    """Possible decision option"""
    id: str
    title: str
    description: str
    pros: List[str] = field(default_factory=list)
    cons: List[str] = field(default_factory=list)
    estimated_impact: Dict[str, Any] = field(default_factory=dict)
    confidence_score: float = 0.0
    risk_score: float = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

@dataclass
class ExecutiveDecision:
    """Executive decision recommendation"""
    id: str
    timestamp: datetime
    type: DecisionType
    priority: DecisionPriority
    title: str
    context: str
    factors: List[DecisionFactor]
    options: List[DecisionOption]
    recommendation: DecisionOption
    confidence: DecisionConfidence
    rationale: str
    implementation_steps: List[str] = field(default_factory=list)
    success_metrics: List[str] = field(default_factory=list)
    review_date: Optional[datetime] = None
    automated: bool = False
    executed: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        data['type'] = self.type.value
        data['priority'] = self.priority.value
        data['confidence'] = self.confidence.value
        if self.review_date:
            data['review_date'] = self.review_date.isoformat()
        return data

class DecisionEngine:
    """Executive decision-making engine"""
    
    def __init__(self):
        # Decision history
        self.decisions: Dict[str, ExecutiveDecision] = {}
        self.decision_outcomes: Dict[str, Dict[str, Any]] = {}
        
        # Decision rules and thresholds
        self.decision_rules: Dict[str, Callable] = {}
        self.automation_thresholds: Dict[DecisionType, float] = {
            DecisionType.FINANCIAL: 0.85,      # High confidence for financial
            DecisionType.STRATEGIC: 0.90,      # Very high for strategic
            DecisionType.OPERATIONAL: 0.75,    # Medium-high for operational
            DecisionType.EMERGENCY: 0.70,      # Lower threshold for emergencies
        }
        
        # Learning from outcomes
        self.decision_weights: Dict[str, float] = defaultdict(lambda: 1.0)
        self.factor_importance: Dict[str, Dict[str, float]] = defaultdict(dict)
        
        # Storage
        self.data_dir = Path("data/decisions")
        self.decisions_file = self.data_dir / "decisions.json"
        self.outcomes_file = self.data_dir / "outcomes.json"
        self.learning_file = self.data_dir / "learning.json"
        
        # Module references (will be injected)
        self.modules = {}
        
        # Initialize
        self._init_storage()
        self._load_data()
        self._setup_decision_rules()
        
        logger.info("DecisionEngine initialized - Executive intelligence online")
    
    def _init_storage(self):
        """Initialize storage"""
        self.data_dir.mkdir(parents=True, exist_ok=True)
    
    def _load_data(self):
        """Load historical decisions and learning data"""
        # Load decisions
        if self.decisions_file.exists():
            try:
                with open(self.decisions_file, 'r') as f:
                    decisions_data = json.load(f)
                    for dec_id, dec_data in decisions_data.items():
                        # Convert back to objects
                        dec_data['timestamp'] = datetime.fromisoformat(dec_data['timestamp'])
                        dec_data['type'] = DecisionType(dec_data['type'])
                        dec_data['priority'] = DecisionPriority(dec_data['priority'])
                        dec_data['confidence'] = DecisionConfidence(dec_data['confidence'])
                        if dec_data.get('review_date'):
                            dec_data['review_date'] = datetime.fromisoformat(dec_data['review_date'])
                        
                        # Reconstruct factors and options
                        dec_data['factors'] = [DecisionFactor(**f) for f in dec_data['factors']]
                        dec_data['options'] = [DecisionOption(**o) for o in dec_data['options']]
                        dec_data['recommendation'] = DecisionOption(**dec_data['recommendation'])
                        
                        self.decisions[dec_id] = ExecutiveDecision(**dec_data)
            except Exception as e:
                logger.error(f"Failed to load decisions: {e}")
        
        # Load outcomes
        if self.outcomes_file.exists():
            try:
                with open(self.outcomes_file, 'r') as f:
                    self.decision_outcomes = json.load(f)
            except Exception as e:
                logger.error(f"Failed to load outcomes: {e}")
        
        # Load learning data
        if self.learning_file.exists():
            try:
                with open(self.learning_file, 'r') as f:
                    learning_data = json.load(f)
                    self.decision_weights = defaultdict(lambda: 1.0, learning_data.get('weights', {}))
                    self.factor_importance = defaultdict(dict, learning_data.get('importance', {}))
            except Exception as e:
                logger.error(f"Failed to load learning data: {e}")
    
    def _save_data(self):
        """Save decisions and learning data"""
        try:
            # Save decisions
            decisions_data = {
                dec_id: dec.to_dict() 
                for dec_id, dec in list(self.decisions.items())[-1000:]  # Keep last 1000
            }
            with open(self.decisions_file, 'w') as f:
                json.dump(decisions_data, f, indent=2)
            
            # Save outcomes
            with open(self.outcomes_file, 'w') as f:
                json.dump(self.decision_outcomes, f, indent=2)
            
            # Save learning data
            learning_data = {
                'weights': dict(self.decision_weights),
                'importance': dict(self.factor_importance)
            }
            with open(self.learning_file, 'w') as f:
                json.dump(learning_data, f, indent=2)
                
        except Exception as e:
            logger.error(f"Failed to save data: {e}")
    
    def _setup_decision_rules(self):
        """Setup automated decision rules"""
        # Financial rules
        self.decision_rules['low_runway'] = self._rule_low_runway
        self.decision_rules['high_burn'] = self._rule_high_burn_rate
        
        # Operational rules
        self.decision_rules['team_burnout'] = self._rule_team_burnout
        self.decision_rules['customer_surge'] = self._rule_customer_surge
        
        # Strategic rules
        self.decision_rules['market_opportunity'] = self._rule_market_opportunity
        self.decision_rules['competitive_threat'] = self._rule_competitive_threat
    
    def inject_modules(self, modules: Dict[str, Any]):
        """Inject module references for data access"""
        self.modules = modules
    
    async def analyze_situation(self, trigger: str = "scheduled") -> List[ExecutiveDecision]:
        """Analyze current situation and generate decisions"""
        decisions = []
        
        # Gather data from all modules
        data = await self._gather_module_data()
        
        # Run decision rules
        for rule_name, rule_func in self.decision_rules.items():
            try:
                decision = await rule_func(data)
                if decision:
                    decisions.append(decision)
            except Exception as e:
                logger.error(f"Decision rule {rule_name} failed: {e}")
        
        # Analyze for ad-hoc decisions
        ad_hoc = await self._analyze_ad_hoc(data)
        decisions.extend(ad_hoc)
        
        # Store decisions
        for decision in decisions:
            self.decisions[decision.id] = decision
            
            # Auto-execute if confidence is high enough
            if self._should_auto_execute(decision):
                await self._execute_decision(decision)
        
        self._save_data()
        return decisions
    
    async def _gather_module_data(self) -> Dict[str, Any]:
        """Gather relevant data from all modules"""
        data = {
            'timestamp': datetime.now(),
            'modules': {}
        }
        
        # Financial data
        if 'finance_controller' in self.modules:
            fc = self.modules['finance_controller']
            data['modules']['finance'] = {
                'total_balance': float(fc.get_total_balance()),
                'burn_rate': self._calculate_burn_rate(fc),
                'runway_days': self._calculate_runway(fc),
                'cash_flow': fc.get_cash_flow()
            }
        
        # Team data
        if 'team_mediator' in self.modules:
            tm = self.modules['team_mediator']
            alignment = tm.calculate_team_alignment()
            data['modules']['team'] = {
                'alignment_score': alignment['score'],
                'energy_levels': self._get_team_energy(tm),
                'conflicts': alignment.get('active_conflicts', 0)
            }
        
        # Strategic data
        if 'strategy_reminder' in self.modules:
            sr = self.modules['strategy_reminder']
            drift = sr.detect_strategic_drift()
            data['modules']['strategy'] = {
                'drift_score': drift.get('overall_drift', 0),
                'overdue_goals': len([g for g in sr.goals.values() if g.target_date < datetime.now()])
            }
        
        # Customer data
        if 'order_fulfillment' in self.modules:
            of = self.modules['order_fulfillment']
            data['modules']['customers'] = {
                'total_orders': len(of.orders),
                'pending_orders': len([o for o in of.orders.values() if o.status.value == 'pending']),
                'fulfillment_rate': self._calculate_fulfillment_rate(of)
            }
        
        # Add more module data as needed...
        
        return data
    
    def _calculate_burn_rate(self, finance_controller) -> float:
        """Calculate monthly burn rate"""
        cash_flow = finance_controller.get_cash_flow()
        expenses = float(cash_flow.get('expenses', 0))
        income = float(cash_flow.get('income', 0))
        return expenses - income
    
    def _calculate_runway(self, finance_controller) -> int:
        """Calculate runway in days"""
        balance = float(finance_controller.get_total_balance())
        burn_rate = self._calculate_burn_rate(finance_controller)
        if burn_rate <= 0:
            return 9999  # Infinite or positive cash flow
        return int(balance / (burn_rate / 30))
    
    def _get_team_energy(self, team_mediator) -> Dict[str, float]:
        """Get team energy levels"""
        energy_map = {
            'high': 1.0,
            'moderate': 0.7,
            'low': 0.4,
            'depleted': 0.1
        }
        
        energy_levels = {}
        for member_id, member in team_mediator.team_members.items():
            energy_levels[member.name] = energy_map.get(member.energy_level.value, 0.5)
        
        return energy_levels
    
    def _calculate_fulfillment_rate(self, order_fulfillment) -> float:
        """Calculate order fulfillment rate"""
        if not order_fulfillment.orders:
            return 1.0
        
        fulfilled = len([o for o in order_fulfillment.orders.values() 
                        if o.status.value in ['delivered', 'shipped']])
        return fulfilled / len(order_fulfillment.orders)
    
    async def _rule_low_runway(self, data: Dict[str, Any]) -> Optional[ExecutiveDecision]:
        """Decision rule for low financial runway"""
        finance_data = data['modules'].get('finance', {})
        runway_days = finance_data.get('runway_days', 365)
        
        if runway_days < 120:  # Less than 4 months
            factors = [
                DecisionFactor("runway_days", runway_days, 2.0, "finance"),
                DecisionFactor("burn_rate", finance_data.get('burn_rate', 0), 1.5, "finance"),
                DecisionFactor("cash_balance", finance_data.get('total_balance', 0), 1.0, "finance")
            ]
            
            options = [
                DecisionOption(
                    id="opt_fundraise",
                    title="Immediate Fundraising Push",
                    description="Launch aggressive fundraising campaign",
                    pros=["Extends runway", "Enables growth", "Validates market"],
                    cons=["Dilution", "Time consuming", "Diverts focus"],
                    estimated_impact={"runway_extension": "+6-12 months", "dilution": "15-25%"},
                    confidence_score=0.85
                ),
                DecisionOption(
                    id="opt_cut_costs",
                    title="Aggressive Cost Reduction",
                    description="Cut all non-essential expenses immediately",
                    pros=["Immediate impact", "No dilution", "Forces efficiency"],
                    cons=["May slow growth", "Team morale risk", "Quality concerns"],
                    estimated_impact={"runway_extension": "+2-3 months", "growth_impact": "-20%"},
                    confidence_score=0.90
                ),
                DecisionOption(
                    id="opt_revenue_sprint",
                    title="Revenue Generation Sprint",
                    description="All hands focus on immediate revenue",
                    pros=["Sustainable solution", "Market validation", "Team alignment"],
                    cons=["May compromise long-term", "Execution risk", "Market timing"],
                    estimated_impact={"revenue_increase": "+$50-100k/mo", "success_probability": "60%"},
                    confidence_score=0.70
                )
            ]
            
            # Determine best option based on context
            if runway_days < 60:
                recommendation = options[1]  # Cut costs first when critical
            else:
                recommendation = options[0]  # Fundraise when there's time
            
            return ExecutiveDecision(
                id=f"dec_runway_{datetime.now().strftime('%Y%m%d%H%M%S')}",
                timestamp=datetime.now(),
                type=DecisionType.FINANCIAL,
                priority=DecisionPriority.CRITICAL if runway_days < 60 else DecisionPriority.HIGH,
                title="Critical: Low Financial Runway Detected",
                context=f"Current runway is {runway_days} days with burn rate of ${finance_data.get('burn_rate', 0):,.0f}/month",
                factors=factors,
                options=options,
                recommendation=recommendation,
                confidence=DecisionConfidence.HIGH,
                rationale=f"With only {runway_days} days of runway, immediate action is required to ensure company survival",
                implementation_steps=[
                    "Call emergency leadership meeting within 24 hours",
                    "Review and prioritize all expenses",
                    "Prepare investor update and pitch deck",
                    "Identify quick revenue opportunities",
                    "Set weekly cash flow reviews"
                ],
                success_metrics=[
                    "Runway extended to 6+ months",
                    "Burn rate reduced by 20%+",
                    "Revenue pipeline increased by 50%"
                ],
                review_date=datetime.now() + timedelta(days=7)
            )
        
        return None
    
    async def _rule_high_burn_rate(self, data: Dict[str, Any]) -> Optional[ExecutiveDecision]:
        """Decision rule for high burn rate"""
        # Implementation similar to above
        pass
    
    async def _rule_team_burnout(self, data: Dict[str, Any]) -> Optional[ExecutiveDecision]:
        """Decision rule for team burnout risk"""
        team_data = data['modules'].get('team', {})
        energy_levels = team_data.get('energy_levels', {})
        
        if energy_levels:
            avg_energy = sum(energy_levels.values()) / len(energy_levels)
            
            if avg_energy < 0.5:  # Low average energy
                factors = [
                    DecisionFactor("average_energy", avg_energy, 2.0, "team"),
                    DecisionFactor("alignment_score", team_data.get('alignment_score', 1.0), 1.5, "team")
                ]
                
                options = [
                    DecisionOption(
                        id="opt_team_reset",
                        title="Team Reset Week",
                        description="Mandatory reduced workload and wellness focus",
                        pros=["Prevents burnout", "Improves long-term productivity", "Shows care"],
                        cons=["Short-term productivity loss", "Project delays", "Client concerns"],
                        estimated_impact={"productivity": "+30% after 2 weeks", "retention": "+90%"},
                        confidence_score=0.88
                    ),
                    DecisionOption(
                        id="opt_hire_support",
                        title="Emergency Hiring",
                        description="Bring in contractors/employees immediately",
                        pros=["Distributes workload", "Brings fresh energy", "Scales capacity"],
                        cons=["Expensive", "Onboarding time", "Culture fit risk"],
                        estimated_impact={"cost": "+$15-25k/mo", "capacity": "+40%"},
                        confidence_score=0.75
                    )
                ]
                
                return ExecutiveDecision(
                    id=f"dec_burnout_{datetime.now().strftime('%Y%m%d%H%M%S')}",
                    timestamp=datetime.now(),
                    type=DecisionType.OPERATIONAL,
                    priority=DecisionPriority.HIGH,
                    title="Team Burnout Risk Detected",
                    context=f"Average team energy at {avg_energy:.1%} - intervention needed",
                    factors=factors,
                    options=options,
                    recommendation=options[0],
                    confidence=DecisionConfidence.HIGH,
                    rationale="Team wellness is critical for sustainable growth",
                    implementation_steps=[
                        "Schedule all-hands meeting today",
                        "Clear non-critical meetings for next week",
                        "Arrange wellness activities",
                        "Review and redistribute workload"
                    ],
                    success_metrics=[
                        "Team energy above 70% within 2 weeks",
                        "Zero team departures",
                        "Productivity increase of 20%+"
                    ]
                )
        
        return None
    
    async def _rule_customer_surge(self, data: Dict[str, Any]) -> Optional[ExecutiveDecision]:
        """Decision rule for customer demand surge"""
        # Implementation
        pass
    
    async def _rule_market_opportunity(self, data: Dict[str, Any]) -> Optional[ExecutiveDecision]:
        """Decision rule for market opportunities"""
        # Implementation
        pass
    
    async def _rule_competitive_threat(self, data: Dict[str, Any]) -> Optional[ExecutiveDecision]:
        """Decision rule for competitive threats"""
        # Implementation
        pass
    
    async def _analyze_ad_hoc(self, data: Dict[str, Any]) -> List[ExecutiveDecision]:
        """Analyze for ad-hoc decision needs"""
        decisions = []
        
        # Look for patterns that don't fit specific rules
        # This would use more sophisticated ML in production
        
        return decisions
    
    def _should_auto_execute(self, decision: ExecutiveDecision) -> bool:
        """Determine if decision should be auto-executed"""
        if decision.priority == DecisionPriority.EMERGENCY:
            return True
        
        threshold = self.automation_thresholds.get(decision.type, 0.85)
        confidence_map = {
            DecisionConfidence.VERY_HIGH: 0.95,
            DecisionConfidence.HIGH: 0.85,
            DecisionConfidence.MEDIUM: 0.65,
            DecisionConfidence.LOW: 0.45
        }
        
        confidence_value = confidence_map.get(decision.confidence, 0.5)
        return confidence_value >= threshold
    
    async def _execute_decision(self, decision: ExecutiveDecision):
        """Execute an automated decision"""
        logger.info(f"Auto-executing decision: {decision.title}")
        
        # Mark as automated and executed
        decision.automated = True
        decision.executed = True
        
        # Execute based on decision type
        if decision.type == DecisionType.FINANCIAL:
            await self._execute_financial_decision(decision)
        elif decision.type == DecisionType.OPERATIONAL:
            await self._execute_operational_decision(decision)
        # Add more execution handlers...
        
        # Record execution
        self.decision_outcomes[decision.id] = {
            'executed_at': datetime.now().isoformat(),
            'automated': True,
            'initial_metrics': self._capture_metrics()
        }
        
        self._save_data()
    
    async def _execute_financial_decision(self, decision: ExecutiveDecision):
        """Execute financial decisions"""
        # This would integrate with actual systems
        # For now, log the action
        logger.info(f"Would execute financial decision: {decision.recommendation.title}")
    
    async def _execute_operational_decision(self, decision: ExecutiveDecision):
        """Execute operational decisions"""
        # This would integrate with actual systems
        logger.info(f"Would execute operational decision: {decision.recommendation.title}")
    
    def _capture_metrics(self) -> Dict[str, Any]:
        """Capture current metrics for outcome tracking"""
        metrics = {
            'timestamp': datetime.now().isoformat()
        }
        
        # Capture key metrics from modules
        if 'finance_controller' in self.modules:
            fc = self.modules['finance_controller']
            metrics['financial'] = {
                'balance': float(fc.get_total_balance()),
                'burn_rate': self._calculate_burn_rate(fc)
            }
        
        return metrics
    
    def record_outcome(self, decision_id: str, outcome: str, metrics: Dict[str, Any]):
        """Record the outcome of a decision"""
        if decision_id not in self.decisions:
            logger.error(f"Decision not found: {decision_id}")
            return
        
        self.decision_outcomes[decision_id]['outcome'] = outcome
        self.decision_outcomes[decision_id]['outcome_metrics'] = metrics
        self.decision_outcomes[decision_id]['outcome_recorded'] = datetime.now().isoformat()
        
        # Learn from outcome
        self._learn_from_outcome(decision_id, outcome, metrics)
        
        self._save_data()
    
    def _learn_from_outcome(self, decision_id: str, outcome: str, metrics: Dict[str, Any]):
        """Update decision weights based on outcomes"""
        decision = self.decisions.get(decision_id)
        if not decision:
            return
        
        # Simple learning: increase weights for successful decisions
        success_score = self._calculate_success_score(outcome, metrics)
        
        # Update factor importance
        for factor in decision.factors:
            key = f"{decision.type.value}_{factor.name}"
            current_importance = self.factor_importance[decision.type.value].get(factor.name, 1.0)
            
            # Adjust importance based on outcome
            if success_score > 0.7:
                new_importance = current_importance * 1.1  # Increase by 10%
            elif success_score < 0.3:
                new_importance = current_importance * 0.9  # Decrease by 10%
            else:
                new_importance = current_importance
            
            self.factor_importance[decision.type.value][factor.name] = min(max(new_importance, 0.1), 5.0)
        
        # Update decision weights
        decision_key = f"{decision.type.value}_{decision.recommendation.id}"
        current_weight = self.decision_weights.get(decision_key, 1.0)
        
        if success_score > 0.7:
            self.decision_weights[decision_key] = min(current_weight * 1.2, 3.0)
        elif success_score < 0.3:
            self.decision_weights[decision_key] = max(current_weight * 0.8, 0.3)
    
    def _calculate_success_score(self, outcome: str, metrics: Dict[str, Any]) -> float:
        """Calculate success score from outcome"""
        # Simple scoring - would be more sophisticated in production
        if outcome == "success":
            return 0.9
        elif outcome == "partial_success":
            return 0.6
        elif outcome == "failure":
            return 0.1
        else:
            return 0.5
    
    def get_decision_history(self, decision_type: Optional[DecisionType] = None,
                           days: int = 30) -> List[ExecutiveDecision]:
        """Get recent decision history"""
        cutoff = datetime.now() - timedelta(days=days)
        
        decisions = []
        for decision in self.decisions.values():
            if decision.timestamp >= cutoff:
                if decision_type is None or decision.type == decision_type:
                    decisions.append(decision)
        
        return sorted(decisions, key=lambda d: d.timestamp, reverse=True)
    
    def get_decision_analytics(self) -> Dict[str, Any]:
        """Get analytics on decision making"""
        total_decisions = len(self.decisions)
        executed_decisions = sum(1 for d in self.decisions.values() if d.executed)
        automated_decisions = sum(1 for d in self.decisions.values() if d.automated)
        
        # Outcome analysis
        successful_outcomes = sum(1 for o in self.decision_outcomes.values() 
                                if o.get('outcome') == 'success')
        
        # Type breakdown
        type_breakdown = defaultdict(int)
        for decision in self.decisions.values():
            type_breakdown[decision.type.value] += 1
        
        # Confidence analysis
        confidence_breakdown = defaultdict(int)
        for decision in self.decisions.values():
            confidence_breakdown[decision.confidence.value] += 1
        
        return {
            'total_decisions': total_decisions,
            'executed_decisions': executed_decisions,
            'automated_decisions': automated_decisions,
            'automation_rate': automated_decisions / total_decisions if total_decisions > 0 else 0,
            'success_rate': successful_outcomes / len(self.decision_outcomes) if self.decision_outcomes else 0,
            'type_breakdown': dict(type_breakdown),
            'confidence_breakdown': dict(confidence_breakdown),
            'average_factor_importance': {
                dt: sum(factors.values()) / len(factors) if factors else 0
                for dt, factors in self.factor_importance.items()
            }
        }

# Singleton instance
_decision_engine_instance = None

def get_decision_engine() -> DecisionEngine:
    """Get singleton decision engine instance"""
    global _decision_engine_instance
    if _decision_engine_instance is None:
        _decision_engine_instance = DecisionEngine()
    return _decision_engine_instance

# Test the decision engine
async def test_decision_engine():
    """Test the decision engine"""
    engine = get_decision_engine()
    
    # Simulate module data injection
    mock_modules = {
        'finance_controller': type('obj', (object,), {
            'get_total_balance': lambda: 45000,
            'get_cash_flow': lambda: {'income': '10000', 'expenses': '25000'}
        })(),
        'team_mediator': type('obj', (object,), {
            'calculate_team_alignment': lambda: {'score': 0.65},
            'team_members': {}
        })()
    }
    
    engine.inject_modules(mock_modules)
    
    # Run analysis
    decisions = await engine.analyze_situation("test")
    
    print(f"\n🧠 Executive Decisions Generated: {len(decisions)}")
    for decision in decisions:
        print(f"\n📋 {decision.title}")
        print(f"   Priority: {decision.priority.value}")
        print(f"   Type: {decision.type.value}")
        print(f"   Recommendation: {decision.recommendation.title}")
        print(f"   Confidence: {decision.confidence.value}")
        print(f"   Auto-execute: {decision.automated}")
    
    # Get analytics
    analytics = engine.get_decision_analytics()
    print(f"\n📊 Decision Analytics:")
    print(f"   Total Decisions: {analytics['total_decisions']}")
    print(f"   Automation Rate: {analytics['automation_rate']:.1%}")

if __name__ == "__main__":
    asyncio.run(test_decision_engine()) 