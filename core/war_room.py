"""
NovaOps Strategic War Room Intelligence
Advanced scenario simulations, metric tracking, and strategic decision support
"""

import os
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Union, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
from pathlib import Path
import statistics
from decimal import Decimal

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('novaops.war_room')

# Business entities
class BusinessEntity(Enum):
    MYSTICONNECT = "mysticonnect"
    MYSTILOUNGE = "mystilounge"
    MYSTIGROW = "mystigrow"
    MYSTIPROP = "mystiprop"
    MYSTIFESTIVAL = "mystifestival"
    MYSTIFARM = "mystifarm"

# Metric types
class MetricType(Enum):
    REVENUE = "revenue"
    EXPENSES = "expenses"
    PROFIT = "profit"
    USER_GROWTH = "user_growth"
    ENGAGEMENT = "engagement"
    BURN_RATE = "burn_rate"
    RUNWAY = "runway"
    ROI = "roi"
    CAC = "cac"  # Customer Acquisition Cost
    LTV = "ltv"  # Lifetime Value

# Scenario types
class ScenarioType(Enum):
    INVESTMENT = "investment"
    EXPANSION = "expansion"
    PIVOT = "pivot"
    COST_CUTTING = "cost_cutting"
    PARTNERSHIP = "partnership"
    MARKET_CHANGE = "market_change"
    REGULATORY = "regulatory"

# Risk levels
class RiskLevel(Enum):
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"

@dataclass
class BusinessMetric:
    """Business performance metric"""
    id: str
    entity: BusinessEntity
    type: MetricType
    value: float
    date: datetime
    metadata: Dict[str, Any]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['entity'] = self.entity.value
        data['type'] = self.type.value
        data['date'] = self.date.isoformat()
        return data

@dataclass
class Scenario:
    """Strategic scenario"""
    id: str
    name: str
    type: ScenarioType
    description: str
    assumptions: Dict[str, Any]
    impacts: Dict[str, float]  # entity -> impact percentage
    probability: float  # 0-1
    timeline_days: int
    created_at: datetime
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['type'] = self.type.value
        data['created_at'] = self.created_at.isoformat()
        return data

@dataclass
class StrategicQuery:
    """Strategic question and answer"""
    id: str
    question: str
    context: Dict[str, Any]
    answer: str
    confidence: float  # 0-1
    supporting_data: List[Dict[str, Any]]
    timestamp: datetime
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        return data

@dataclass
class VulnerabilityWindow:
    """Identified vulnerability period"""
    id: str
    entity: BusinessEntity
    risk_level: RiskLevel
    description: str
    start_date: datetime
    end_date: datetime
    mitigation_actions: List[str]
    impact_if_unaddressed: float  # potential loss
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['entity'] = self.entity.value
        data['risk_level'] = self.risk_level.value
        data['start_date'] = self.start_date.isoformat()
        data['end_date'] = self.end_date.isoformat()
        return data

class WarRoom:
    """Main strategic war room intelligence system"""
    
    def __init__(self):
        # Storage
        self.data_dir = Path("data/war_room")
        self.metrics_file = self.data_dir / "business_metrics.json"
        self.scenarios_file = self.data_dir / "scenarios.json"
        self.queries_file = self.data_dir / "strategic_queries.json"
        self.vulnerabilities_file = self.data_dir / "vulnerabilities.json"
        
        # State
        self.business_metrics: List[BusinessMetric] = []
        self.scenarios: Dict[str, Scenario] = {}
        self.strategic_queries: List[StrategicQuery] = []
        self.vulnerabilities: Dict[str, VulnerabilityWindow] = {}
        
        # Business assumptions
        self.entity_configs = {
            BusinessEntity.MYSTICONNECT: {
                'monthly_burn': 50000,
                'revenue_per_user': 20,
                'growth_rate': 0.15  # 15% monthly
            },
            BusinessEntity.MYSTILOUNGE: {
                'monthly_burn': 30000,
                'revenue_per_customer': 150,
                'growth_rate': 0.10
            },
            BusinessEntity.MYSTIGROW: {
                'monthly_burn': 20000,
                'revenue_per_sale': 100,
                'growth_rate': 0.12
            }
        }
        
        # Initialize
        self._init_storage()
        self._load_data()
        self._seed_initial_metrics()
        
        logger.info("WarRoom initialized")
    
    def _init_storage(self):
        """Initialize storage directories"""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        for file in [self.metrics_file, self.scenarios_file, self.queries_file, self.vulnerabilities_file]:
            if not file.exists():
                file.write_text('{}' if file == self.metrics_file else '[]')
    
    def _load_data(self):
        """Load war room data"""
        # Load metrics
        try:
            with open(self.metrics_file, 'r') as f:
                data = json.load(f)
                if isinstance(data, list):
                    for metric_data in data:
                        metric_data['entity'] = BusinessEntity(metric_data['entity'])
                        metric_data['type'] = MetricType(metric_data['type'])
                        metric_data['date'] = datetime.fromisoformat(metric_data['date'])
                        self.business_metrics.append(BusinessMetric(**metric_data))
            logger.info(f"Loaded {len(self.business_metrics)} business metrics")
        except Exception as e:
            logger.error(f"Failed to load metrics: {e}")
        
        # Load scenarios
        try:
            with open(self.scenarios_file, 'r') as f:
                data = json.load(f)
                # Handle both formats: direct dict or wrapped in "scenarios"
                if isinstance(data, dict):
                    if 'scenarios' in data:
                        scenarios_data = data['scenarios']
                    else:
                        scenarios_data = data
                    
                    for scenario_id, scenario_data in scenarios_data.items():
                        scenario_data['type'] = ScenarioType(scenario_data['type'])
                        scenario_data['created_at'] = datetime.fromisoformat(scenario_data['created_at'])
                        self.scenarios[scenario_id] = Scenario(**scenario_data)
            logger.info(f"Loaded {len(self.scenarios)} scenarios")
        except Exception as e:
            logger.error(f"Failed to load scenarios: {e}")
    
    def _save_metrics(self):
        """Save business metrics"""
        try:
            data = [metric.to_dict() for metric in self.business_metrics[-10000:]]  # Keep last 10k
            with open(self.metrics_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save metrics: {e}")
    
    def _save_scenarios(self):
        """Save scenarios"""
        try:
            data = {scenario_id: scenario.to_dict() for scenario_id, scenario in self.scenarios.items()}
            with open(self.scenarios_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save scenarios: {e}")
    
    def _save_queries(self):
        """Save strategic queries"""
        try:
            data = [query.to_dict() for query in self.strategic_queries[-1000:]]  # Keep last 1000
            with open(self.queries_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save queries: {e}")
    
    def _seed_initial_metrics(self):
        """Seed initial metrics if none exist"""
        if not self.business_metrics:
            # Add some mock initial metrics
            for entity in [BusinessEntity.MYSTICONNECT, BusinessEntity.MYSTILOUNGE, BusinessEntity.MYSTIGROW]:
                config = self.entity_configs.get(entity, {})
                
                # Revenue
                self.record_metric(
                    entity=entity,
                    type=MetricType.REVENUE,
                    value=config.get('monthly_burn', 30000) * 0.8,  # 80% of burn as revenue
                    metadata={'source': 'initial_seed'}
                )
                
                # Expenses
                self.record_metric(
                    entity=entity,
                    type=MetricType.EXPENSES,
                    value=config.get('monthly_burn', 30000),
                    metadata={'source': 'initial_seed'}
                )
    
    def record_metric(self, entity: Union[str, BusinessEntity], type: Union[str, MetricType],
                     value: float, date: Optional[datetime] = None,
                     metadata: Optional[Dict[str, Any]] = None) -> BusinessMetric:
        """Record a business metric"""
        # Convert types
        if isinstance(entity, str):
            entity = BusinessEntity(entity)
        if isinstance(type, str):
            type = MetricType(type)
        
        # Create metric
        metric = BusinessMetric(
            id=f"metric_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(self.business_metrics)}",
            entity=entity,
            type=type,
            value=value,
            date=date or datetime.now(),
            metadata=metadata or {}
        )
        
        # Store metric
        self.business_metrics.append(metric)
        self._save_metrics()
        
        logger.info(f"Recorded metric: {entity.value} - {type.value}: {value}")
        return metric
    
    def get_current_metrics(self, entity: Union[str, BusinessEntity]) -> Dict[MetricType, float]:
        """Get current metrics for an entity"""
        if isinstance(entity, str):
            entity = BusinessEntity(entity)
        
        # Get most recent metric of each type
        current = {}
        for metric_type in MetricType:
            entity_metrics = [m for m in self.business_metrics 
                            if m.entity == entity and m.type == metric_type]
            if entity_metrics:
                # Get most recent
                latest = max(entity_metrics, key=lambda m: m.date)
                current[metric_type] = latest.value
        
        return current
    
    def calculate_burn_rate(self, entity: Union[str, BusinessEntity], days: int = 30) -> float:
        """Calculate burn rate for an entity"""
        if isinstance(entity, str):
            entity = BusinessEntity(entity)
        
        # Get expenses over period
        cutoff = datetime.now() - timedelta(days=days)
        expenses = [m for m in self.business_metrics 
                   if m.entity == entity and m.type == MetricType.EXPENSES and m.date > cutoff]
        
        if not expenses:
            return self.entity_configs.get(entity, {}).get('monthly_burn', 0)
        
        total_expenses = sum(m.value for m in expenses)
        return total_expenses / (days / 30)  # Monthly burn rate
    
    def calculate_runway(self, entity: Union[str, BusinessEntity], cash_available: float) -> int:
        """Calculate runway in days"""
        burn_rate = self.calculate_burn_rate(entity)
        if burn_rate <= 0:
            return 365 * 10  # 10 years if no burn
        
        monthly_runway = cash_available / burn_rate
        return int(monthly_runway * 30)
    
    def calculate_roi(self, entity: Union[str, BusinessEntity], days: int = 90) -> float:
        """Calculate ROI for an entity"""
        if isinstance(entity, str):
            entity = BusinessEntity(entity)
        
        cutoff = datetime.now() - timedelta(days=days)
        
        # Get revenue and expenses
        revenue = sum(m.value for m in self.business_metrics 
                     if m.entity == entity and m.type == MetricType.REVENUE and m.date > cutoff)
        expenses = sum(m.value for m in self.business_metrics 
                      if m.entity == entity and m.type == MetricType.EXPENSES and m.date > cutoff)
        
        if expenses == 0:
            return 0
        
        return ((revenue - expenses) / expenses) * 100
    
    def simulate_scenario(self, name: str, type: Union[str, ScenarioType],
                         description: str, assumptions: Dict[str, Any],
                         impacts: Dict[str, float], probability: float = 0.5,
                         timeline_days: int = 90) -> Scenario:
        """Create and simulate a scenario"""
        # Convert type
        if isinstance(type, str):
            type = ScenarioType(type)
        
        # Create scenario
        scenario = Scenario(
            id=f"scenario_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(self.scenarios)}",
            name=name,
            type=type,
            description=description,
            assumptions=assumptions,
            impacts=impacts,
            probability=probability,
            timeline_days=timeline_days,
            created_at=datetime.now()
        )
        
        # Store scenario
        self.scenarios[scenario.id] = scenario
        self._save_scenarios()
        
        logger.info(f"Created scenario: {scenario.id} - {name}")
        return scenario
    
    def run_scenario_analysis(self, scenario_id: str) -> Dict[str, Any]:
        """Run detailed analysis on a scenario"""
        scenario = self.scenarios.get(scenario_id)
        if not scenario:
            return {'error': 'Scenario not found'}
        
        analysis = {
            'scenario': scenario.to_dict(),
            'impact_analysis': {},
            'risk_assessment': {},
            'recommendations': []
        }
        
        # Analyze impact on each entity
        for entity_name, impact_pct in scenario.impacts.items():
            entity = BusinessEntity(entity_name)
            current_metrics = self.get_current_metrics(entity)
            
            # Calculate projected metrics
            projected = {}
            for metric_type, current_value in current_metrics.items():
                if metric_type == MetricType.REVENUE:
                    projected[metric_type] = current_value * (1 + impact_pct)
                elif metric_type == MetricType.EXPENSES:
                    projected[metric_type] = current_value * (1 + impact_pct * 0.5)  # Expenses scale less
            
            # Calculate new burn rate and runway
            new_burn = projected.get(MetricType.EXPENSES, 0) - projected.get(MetricType.REVENUE, 0)
            
            analysis['impact_analysis'][entity_name] = {
                'current_metrics': {k.value: v for k, v in current_metrics.items()},
                'projected_metrics': {k.value: v for k, v in projected.items()},
                'burn_rate_change': new_burn - (current_metrics.get(MetricType.EXPENSES, 0) - 
                                               current_metrics.get(MetricType.REVENUE, 0)),
                'impact_severity': self._assess_impact_severity(impact_pct)
            }
        
        # Risk assessment
        overall_risk = self._assess_scenario_risk(scenario)
        analysis['risk_assessment'] = {
            'probability': scenario.probability,
            'overall_risk': overall_risk.value,
            'risk_factors': self._identify_risk_factors(scenario)
        }
        
        # Generate recommendations
        analysis['recommendations'] = self._generate_scenario_recommendations(scenario, analysis)
        
        return analysis
    
    def _assess_impact_severity(self, impact_pct: float) -> str:
        """Assess severity of impact"""
        if abs(impact_pct) < 0.1:
            return "low"
        elif abs(impact_pct) < 0.25:
            return "moderate"
        elif abs(impact_pct) < 0.5:
            return "high"
        else:
            return "critical"
    
    def _assess_scenario_risk(self, scenario: Scenario) -> RiskLevel:
        """Assess overall risk level of scenario"""
        # Consider probability and average impact
        avg_impact = statistics.mean(abs(i) for i in scenario.impacts.values())
        risk_score = scenario.probability * avg_impact
        
        if risk_score < 0.1:
            return RiskLevel.LOW
        elif risk_score < 0.25:
            return RiskLevel.MODERATE
        elif risk_score < 0.5:
            return RiskLevel.HIGH
        else:
            return RiskLevel.CRITICAL
    
    def _identify_risk_factors(self, scenario: Scenario) -> List[str]:
        """Identify key risk factors in scenario"""
        risks = []
        
        # Check assumptions
        if scenario.assumptions.get('market_downturn'):
            risks.append("Market conditions uncertainty")
        if scenario.assumptions.get('regulatory_change'):
            risks.append("Regulatory compliance risk")
        if scenario.assumptions.get('competition_increase'):
            risks.append("Competitive pressure")
        
        # Check timeline
        if scenario.timeline_days < 30:
            risks.append("Short timeline for adaptation")
        
        # Check impacts
        if any(impact < -0.3 for impact in scenario.impacts.values()):
            risks.append("Severe negative impact potential")
        
        return risks
    
    def _generate_scenario_recommendations(self, scenario: Scenario, analysis: Dict[str, Any]) -> List[str]:
        """Generate recommendations based on scenario analysis"""
        recommendations = []
        
        # Based on scenario type
        if scenario.type == ScenarioType.EXPANSION:
            recommendations.append("Ensure adequate cash reserves before expansion")
            recommendations.append("Consider phased rollout to minimize risk")
        elif scenario.type == ScenarioType.INVESTMENT:
            recommendations.append("Diversify funding sources")
            recommendations.append("Maintain 6-month runway buffer")
        elif scenario.type == ScenarioType.REGULATORY:
            recommendations.append("Consult legal counsel immediately")
            recommendations.append("Prepare compliance documentation")
        
        # Based on risk level
        risk_level = analysis['risk_assessment']['overall_risk']
        if risk_level in ['high', 'critical']:
            recommendations.append("Develop detailed contingency plans")
            recommendations.append("Consider risk mitigation strategies")
        
        return recommendations
    
    def answer_strategic_query(self, question: str, context: Optional[Dict[str, Any]] = None) -> StrategicQuery:
        """Answer a high-level strategic query"""
        context = context or {}
        
        # Analyze question type
        question_lower = question.lower()
        
        # Initialize response
        answer = ""
        confidence = 0.0
        supporting_data = []
        
        # ROI questions
        if 'roi' in question_lower or 'return' in question_lower:
            roi_data = {}
            for entity in BusinessEntity:
                if entity in self.entity_configs:
                    roi = self.calculate_roi(entity)
                    roi_data[entity.value] = roi
            
            # Find highest ROI
            if roi_data:
                best_entity = max(roi_data.items(), key=lambda x: x[1])
                answer = f"{best_entity[0]} has the highest ROI at {best_entity[1]:.1f}%"
                confidence = 0.9
                supporting_data = [{'entity_roi': roi_data}]
        
        # Vulnerability questions
        elif 'vulnerability' in question_lower or 'risk' in question_lower:
            vulnerabilities = self._identify_vulnerabilities()
            if vulnerabilities:
                highest_risk = max(vulnerabilities, key=lambda v: v['severity'])
                answer = f"Highest risk: {highest_risk['description']} ({highest_risk['entity']})"
                confidence = 0.85
                supporting_data = vulnerabilities[:3]
            else:
                answer = "No critical vulnerabilities identified in the next 60 days"
                confidence = 0.8
        
        # Expansion/delay questions
        elif 'delay' in question_lower or 'expand' in question_lower:
            # Analyze specific entity mentioned
            entity_mentioned = None
            for entity in BusinessEntity:
                if entity.value in question_lower:
                    entity_mentioned = entity
                    break
            
            if entity_mentioned:
                current_runway = self.calculate_runway(entity_mentioned, 500000)  # Assume 500k cash
                impact = self._simulate_delay_impact(entity_mentioned, 90)  # 3 month delay
                
                answer = f"3-month delay would save ${impact['cost_savings']:,.0f} and extend runway by {impact['runway_extension']} days"
                confidence = 0.75
                supporting_data = [impact]
        
        # Default strategic analysis
        else:
            answer = "Please provide more specific strategic questions about ROI, vulnerabilities, or business decisions"
            confidence = 0.3
        
        # Create query record
        query = StrategicQuery(
            id=f"query_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(self.strategic_queries)}",
            question=question,
            context=context,
            answer=answer,
            confidence=confidence,
            supporting_data=supporting_data,
            timestamp=datetime.now()
        )
        
        # Store query
        self.strategic_queries.append(query)
        self._save_queries()
        
        return query
    
    def _identify_vulnerabilities(self) -> List[Dict[str, Any]]:
        """Identify current vulnerabilities"""
        vulnerabilities = []
        
        for entity in BusinessEntity:
            if entity not in self.entity_configs:
                continue
            
            # Check burn rate
            burn_rate = self.calculate_burn_rate(entity)
            runway = self.calculate_runway(entity, 500000)  # Assume 500k cash
            
            if runway < 180:  # Less than 6 months
                vulnerabilities.append({
                    'entity': entity.value,
                    'type': 'runway',
                    'severity': 0.8 if runway < 90 else 0.5,
                    'description': f"Only {runway} days of runway remaining",
                    'mitigation': 'Reduce burn rate or secure additional funding'
                })
            
            # Check ROI
            roi = self.calculate_roi(entity)
            if roi < -20:  # Losing more than 20%
                vulnerabilities.append({
                    'entity': entity.value,
                    'type': 'profitability',
                    'severity': 0.7,
                    'description': f"Negative ROI of {roi:.1f}%",
                    'mitigation': 'Increase revenue or reduce expenses'
                })
        
        return sorted(vulnerabilities, key=lambda x: x['severity'], reverse=True)
    
    def _simulate_delay_impact(self, entity: BusinessEntity, delay_days: int) -> Dict[str, Any]:
        """Simulate impact of delaying an expansion"""
        config = self.entity_configs.get(entity, {})
        monthly_burn = config.get('monthly_burn', 30000)
        
        # Calculate savings
        cost_savings = (monthly_burn * delay_days) / 30
        
        # Calculate runway extension
        current_runway = self.calculate_runway(entity, 500000)
        new_runway = self.calculate_runway(entity, 500000 + cost_savings)
        
        return {
            'delay_days': delay_days,
            'cost_savings': cost_savings,
            'runway_extension': new_runway - current_runway,
            'opportunity_cost': cost_savings * 0.2  # Assume 20% potential return
        }
    
    def generate_war_room_report(self) -> Dict[str, Any]:
        """Generate comprehensive war room intelligence report"""
        report = {
            'generated_at': datetime.now().isoformat(),
            'entity_performance': {},
            'scenarios': {
                'total': len(self.scenarios),
                'by_type': {},
                'high_risk': []
            },
            'strategic_insights': [],
            'vulnerabilities': self._identify_vulnerabilities(),
            'recommendations': []
        }
        
        # Entity performance
        for entity in BusinessEntity:
            if entity in self.entity_configs:
                metrics = self.get_current_metrics(entity)
                report['entity_performance'][entity.value] = {
                    'current_metrics': {k.value: v for k, v in metrics.items()},
                    'burn_rate': self.calculate_burn_rate(entity),
                    'roi_90d': self.calculate_roi(entity),
                    'runway_days': self.calculate_runway(entity, 500000)
                }
        
        # Scenario analysis
        for scenario in self.scenarios.values():
            type_key = scenario.type.value
            report['scenarios']['by_type'][type_key] = report['scenarios']['by_type'].get(type_key, 0) + 1
            
            # Identify high risk scenarios
            if self._assess_scenario_risk(scenario) in [RiskLevel.HIGH, RiskLevel.CRITICAL]:
                report['scenarios']['high_risk'].append({
                    'name': scenario.name,
                    'type': scenario.type.value,
                    'probability': scenario.probability
                })
        
        # Strategic insights
        if report['entity_performance']:
            # Find best performing entity
            best_roi = max(report['entity_performance'].items(), 
                         key=lambda x: x[1].get('roi_90d', 0))
            report['strategic_insights'].append(
                f"{best_roi[0]} showing strongest performance with {best_roi[1]['roi_90d']:.1f}% ROI"
            )
            
            # Find entities at risk
            for entity, perf in report['entity_performance'].items():
                if perf['runway_days'] < 180:
                    report['strategic_insights'].append(
                        f"{entity} has only {perf['runway_days']} days runway - funding needed"
                    )
        
        # Generate recommendations
        report['recommendations'] = self._generate_strategic_recommendations(report)
        
        return report
    
    def _generate_strategic_recommendations(self, report: Dict[str, Any]) -> List[str]:
        """Generate strategic recommendations based on current state"""
        recommendations = []
        
        # Based on vulnerabilities
        for vuln in report['vulnerabilities'][:3]:
            if vuln['type'] == 'runway':
                recommendations.append(f"Urgent: Address {vuln['entity']} runway - {vuln['mitigation']}")
            elif vuln['type'] == 'profitability':
                recommendations.append(f"Improve {vuln['entity']} unit economics")
        
        # Based on performance
        for entity, perf in report['entity_performance'].items():
            if perf['roi_90d'] > 20:
                recommendations.append(f"Consider scaling {entity} - strong ROI performance")
            elif perf['roi_90d'] < -10:
                recommendations.append(f"Review {entity} strategy - negative returns")
        
        return recommendations[:5]  # Top 5 recommendations

# Singleton instance
_war_room_instance = None

def get_war_room() -> WarRoom:
    """Get the singleton WarRoom instance"""
    global _war_room_instance
    if _war_room_instance is None:
        _war_room_instance = WarRoom()
    return _war_room_instance

# Test functionality
def main():
    """Test the war room"""
    war_room = get_war_room()
    
    # Record some test metrics
    war_room.record_metric(BusinessEntity.MYSTICONNECT, MetricType.REVENUE, 45000)
    war_room.record_metric(BusinessEntity.MYSTICONNECT, MetricType.EXPENSES, 55000)
    
    # Create a scenario
    scenario = war_room.simulate_scenario(
        name="Lounge Expansion Delay",
        type=ScenarioType.EXPANSION,
        description="Delay MystiLounge expansion by 3 months",
        assumptions={'market_conditions': 'stable', 'team_capacity': 'limited'},
        impacts={'mystilounge': -0.3, 'mysticonnect': 0.1},  # 30% reduction, 10% benefit
        probability=0.7
    )
    
    # Run scenario analysis
    print("\n📊 Scenario Analysis:")
    analysis = war_room.run_scenario_analysis(scenario.id)
    print(f"  Risk Level: {analysis['risk_assessment']['overall_risk']}")
    print(f"  Recommendations: {analysis['recommendations']}")
    
    # Answer strategic queries
    print("\n🤔 Strategic Queries:")
    
    query1 = war_room.answer_strategic_query("Which business has the highest ROI right now?")
    print(f"  Q: {query1.question}")
    print(f"  A: {query1.answer} (Confidence: {query1.confidence:.0%})")
    
    query2 = war_room.answer_strategic_query("What's our 60-day vulnerability window?")
    print(f"\n  Q: {query2.question}")
    print(f"  A: {query2.answer} (Confidence: {query2.confidence:.0%})")
    
    # Generate report
    print("\n📈 War Room Report:")
    report = war_room.generate_war_room_report()
    print(f"  Entities Tracked: {len(report['entity_performance'])}")
    print(f"  High Risk Scenarios: {len(report['scenarios']['high_risk'])}")
    print(f"  Vulnerabilities: {len(report['vulnerabilities'])}")
    print(f"\n  Top Recommendations:")
    for rec in report['recommendations'][:3]:
        print(f"    - {rec}")

if __name__ == "__main__":
    main() 