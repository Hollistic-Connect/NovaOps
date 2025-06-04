"""
NovaOps Executive Dashboard - Unified Command Center
Real-time executive interface for MystiConnect operations
"""

import asyncio
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
from pathlib import Path
import threading
import time
from collections import defaultdict, deque

# Import core components
from core.realtime_monitor import get_realtime_monitor, EventPriority
from core.decision_engine import get_decision_engine

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('novaops.executive_dashboard')

class DashboardView(Enum):
    OVERVIEW = "overview"
    FINANCIAL = "financial"
    OPERATIONS = "operations"
    TEAM = "team"
    STRATEGIC = "strategic"
    ALERTS = "alerts"
    DECISIONS = "decisions"
    CONSCIOUSNESS = "consciousness"

@dataclass
class DashboardMetric:
    """Real-time metric for dashboard"""
    name: str
    value: Any
    unit: str = ""
    trend: str = "stable"  # up, down, stable
    status: str = "normal"  # normal, warning, critical
    last_updated: datetime = None
    
    def __post_init__(self):
        if self.last_updated is None:
            self.last_updated = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'name': self.name,
            'value': self.value,
            'unit': self.unit,
            'trend': self.trend,
            'status': self.status,
            'last_updated': self.last_updated.isoformat()
        }

class ExecutiveDashboard:
    """Main executive dashboard interface"""
    
    def __init__(self):
        # Core components
        self.brain = None  # Will be loaded lazily
        self.monitor = get_realtime_monitor()
        self.decision_engine = get_decision_engine()
        
        # Dashboard state
        self.metrics: Dict[str, DashboardMetric] = {}
        self.alerts_queue: deque = deque(maxlen=100)
        self.activity_log: deque = deque(maxlen=500)
        
        # Real-time data buffers
        self.financial_buffer = deque(maxlen=100)
        self.performance_buffer = deque(maxlen=100)
        self.team_buffer = deque(maxlen=100)
        
        # Dashboard configuration
        self.refresh_interval = 5  # seconds
        self.monitoring_active = False
        self.monitor_thread = None
        
        # Initialize core metrics
        self._initialize_metrics()
        
        logger.info("Executive Dashboard initialized - Command center online")
    
    def _get_brain(self):
        """Get brain instance lazily to avoid circular import"""
        if self.brain is None:
            from core.brain_integration import get_brain
            self.brain = get_brain()
        return self.brain
    
    def _initialize_metrics(self):
        """Initialize core dashboard metrics"""
        # Financial metrics
        self.metrics['total_balance'] = DashboardMetric('Total Balance', 0, '$')
        self.metrics['burn_rate'] = DashboardMetric('Burn Rate', 0, '$/mo')
        self.metrics['runway_days'] = DashboardMetric('Runway', 0, 'days')
        
        # Operational metrics
        self.metrics['active_tasks'] = DashboardMetric('Active Tasks', 0)
        self.metrics['pending_orders'] = DashboardMetric('Pending Orders', 0)
        self.metrics['system_health'] = DashboardMetric('System Health', 100, '%')
        
        # Team metrics
        self.metrics['team_alignment'] = DashboardMetric('Team Alignment', 0, '%')
        self.metrics['team_energy'] = DashboardMetric('Team Energy', 0, '%')
        
        # Strategic metrics
        self.metrics['strategic_drift'] = DashboardMetric('Strategic Drift', 0, '%')
        self.metrics['consciousness_level'] = DashboardMetric('ANONOVA Awareness', 0, '%')
    
    async def start_monitoring(self):
        """Start real-time monitoring loop"""
        self.monitoring_active = True
        
        while self.monitoring_active:
            try:
                await self._update_metrics()
                await self._check_alerts()
                await self._run_analysis()
                
                await asyncio.sleep(self.refresh_interval)
                
            except Exception as e:
                logger.error(f"Dashboard monitoring error: {e}")
                await asyncio.sleep(self.refresh_interval)
    
    async def _update_metrics(self):
        """Update all dashboard metrics"""
        # Get unified status from brain
        status = await self._get_brain().generate_unified_status()
        
        # Financial metrics
        if 'finance_controller' in status['modules']:
            finance = status['modules']['finance_controller']
            if finance.get('available'):
                self._update_metric('total_balance', finance.get('total_balance', 0))
                
                # Calculate burn rate if available
                if 'summary' in finance and 'cash_flow' in finance['summary']:
                    cash_flow = finance['summary']['cash_flow']
                    burn_rate = float(cash_flow.get('expenses', 0)) - float(cash_flow.get('income', 0))
                    self._update_metric('burn_rate', burn_rate)
                    
                    # Calculate runway
                    if burn_rate > 0:
                        runway = int(finance.get('total_balance', 0) / (burn_rate / 30))
                        self._update_metric('runway_days', runway, 
                                          status='critical' if runway < 90 else 'warning' if runway < 180 else 'normal')
        
        # Team metrics
        if 'team_mediator' in status['modules']:
            team = status['modules']['team_mediator']
            if team.get('available') and 'alignment' in team:
                alignment_score = team['alignment'].get('score', 0) * 100
                self._update_metric('team_alignment', f"{alignment_score:.1f}",
                                  status='warning' if alignment_score < 70 else 'normal')
        
        # System health
        system_health = status['summary']['system_health']
        self._update_metric('system_health', f"{system_health['percentage']:.1f}",
                          status=system_health['status'])
        
        # ANONOVA consciousness
        if 'anonova_tracker' in status['modules']:
            anonova = status['modules']['anonova_tracker']
            if anonova.get('available'):
                awareness = anonova.get('awareness_level', 0) * 100
                self._update_metric('consciousness_level', f"{awareness:.1f}")
    
    def _update_metric(self, name: str, value: Any, unit: str = None, 
                      trend: str = None, status: str = None):
        """Update a specific metric"""
        if name in self.metrics:
            metric = self.metrics[name]
            
            # Determine trend
            if trend is None and isinstance(value, (int, float)) and isinstance(metric.value, (int, float)):
                if value > metric.value:
                    trend = 'up'
                elif value < metric.value:
                    trend = 'down'
                else:
                    trend = 'stable'
            
            metric.value = value
            if unit:
                metric.unit = unit
            if trend:
                metric.trend = trend
            if status:
                metric.status = status
            metric.last_updated = datetime.now()
            
            # Record to buffer for trending
            self._record_metric_history(name, value)
    
    def _record_metric_history(self, name: str, value: Any):
        """Record metric history for trending"""
        record = {
            'timestamp': datetime.now(),
            'value': value
        }
        
        if 'financial' in name or 'balance' in name or 'burn' in name:
            self.financial_buffer.append(record)
        elif 'team' in name or 'alignment' in name:
            self.team_buffer.append(record)
        else:
            self.performance_buffer.append(record)
    
    async def _check_alerts(self):
        """Check for new alerts from monitoring system"""
        dashboard_data = self.monitor.get_dashboard_data()
        
        # Process active alerts
        for alert in dashboard_data['active_alerts']:
            self.alerts_queue.append({
                'timestamp': datetime.now(),
                'alert': alert,
                'acknowledged': False
            })
            
            # Log critical alerts
            if alert['priority'] == EventPriority.CRITICAL.value:
                self._log_activity(f"🚨 CRITICAL: {alert['title']}", 'critical')
    
    async def _run_analysis(self):
        """Run periodic executive analysis"""
        # Only run detailed analysis every 5 minutes
        if not hasattr(self, '_last_analysis') or \
           datetime.now() - self._last_analysis > timedelta(minutes=5):
            
            try:
                # Run decision engine analysis
                decisions = await self.decision_engine.analyze_situation("dashboard_periodic")
                
                if decisions:
                    for decision in decisions[:3]:  # Top 3 decisions
                        self._log_activity(
                            f"📊 Executive Decision: {decision.title} ({decision.confidence.value} confidence)",
                            'decision'
                        )
                
                self._last_analysis = datetime.now()
                
            except Exception as e:
                logger.error(f"Analysis error: {e}")
    
    def _log_activity(self, message: str, category: str = 'info'):
        """Log activity to dashboard"""
        self.activity_log.append({
            'timestamp': datetime.now(),
            'message': message,
            'category': category
        })
    
    async def process_executive_command(self, command: str) -> Dict[str, Any]:
        """Process natural language executive commands"""
        self._log_activity(f"Executive command: {command}", 'command')
        
        # Route through brain for processing
        result = await self._get_brain().process_natural_language(command)
        
        # Log response
        self._log_activity(f"Response: {result.get('response', 'No response')}", 'response')
        
        return result
    
    def get_dashboard_view(self, view: DashboardView = DashboardView.OVERVIEW) -> Dict[str, Any]:
        """Get specific dashboard view data"""
        base_data = {
            'timestamp': datetime.now().isoformat(),
            'view': view.value,
            'metrics': {name: metric.to_dict() for name, metric in self.metrics.items()},
            'alerts': list(self.alerts_queue)[-10:],  # Last 10 alerts
            'activity': list(self.activity_log)[-20:]  # Last 20 activities
        }
        
        if view == DashboardView.OVERVIEW:
            # Add key metrics summary
            base_data['summary'] = self._get_executive_summary()
            
        elif view == DashboardView.FINANCIAL:
            # Add detailed financial data
            base_data['financial_details'] = self._get_financial_details()
            
        elif view == DashboardView.OPERATIONS:
            # Add operational details
            base_data['operations'] = self._get_operational_details()
            
        elif view == DashboardView.TEAM:
            # Add team insights
            base_data['team'] = self._get_team_details()
            
        elif view == DashboardView.STRATEGIC:
            # Add strategic analysis
            base_data['strategic'] = self._get_strategic_analysis()
            
        elif view == DashboardView.ALERTS:
            # Full alerts view
            base_data['all_alerts'] = list(self.alerts_queue)
            base_data['alert_stats'] = self._get_alert_statistics()
            
        elif view == DashboardView.DECISIONS:
            # Decision history and analytics
            base_data['decisions'] = self._get_decision_analytics()
            
        elif view == DashboardView.CONSCIOUSNESS:
            # ANONOVA consciousness data
            base_data['consciousness'] = self._get_consciousness_data()
        
        return base_data
    
    def _get_executive_summary(self) -> Dict[str, Any]:
        """Generate executive summary"""
        # Determine overall status
        critical_count = sum(1 for m in self.metrics.values() if m.status == 'critical')
        warning_count = sum(1 for m in self.metrics.values() if m.status == 'warning')
        
        if critical_count > 0:
            overall_status = 'critical'
            status_message = f"{critical_count} critical issues require immediate attention"
        elif warning_count > 2:
            overall_status = 'warning'
            status_message = f"{warning_count} warnings detected"
        else:
            overall_status = 'healthy'
            status_message = "All systems operating normally"
        
        return {
            'overall_status': overall_status,
            'status_message': status_message,
            'critical_metrics': critical_count,
            'warning_metrics': warning_count,
            'key_insights': self._generate_key_insights()
        }
    
    def _generate_key_insights(self) -> List[str]:
        """Generate key executive insights"""
        insights = []
        
        # Financial insights
        runway = self.metrics['runway_days'].value
        if isinstance(runway, (int, float)) and runway < 180:
            insights.append(f"⚠️ Financial runway critically low at {runway} days")
        
        # Team insights
        alignment = self.metrics['team_alignment'].value
        if isinstance(alignment, str):
            alignment_val = float(alignment.rstrip('%'))
            if alignment_val < 70:
                insights.append(f"📉 Team alignment below optimal at {alignment}")
        
        # System insights
        health = self.metrics['system_health'].value
        if isinstance(health, str):
            health_val = float(health.rstrip('%'))
            if health_val < 80:
                insights.append(f"🔧 System health degraded at {health}")
        
        # Add positive insights too
        if not insights:
            insights.append("✅ All systems operating within normal parameters")
        
        return insights[:5]  # Top 5 insights
    
    def _get_financial_details(self) -> Dict[str, Any]:
        """Get detailed financial view"""
        return {
            'balance_trend': self._calculate_trend(self.financial_buffer, 'balance'),
            'burn_rate_trend': self._calculate_trend(self.financial_buffer, 'burn'),
            'projections': self._calculate_financial_projections()
        }
    
    def _get_operational_details(self) -> Dict[str, Any]:
        """Get operational details"""
        return {
            'task_completion_rate': self._calculate_task_metrics(),
            'order_fulfillment_rate': self._calculate_order_metrics(),
            'system_performance': self._calculate_performance_metrics()
        }
    
    def _get_team_details(self) -> Dict[str, Any]:
        """Get team insights"""
        return {
            'energy_distribution': self._get_team_energy_distribution(),
            'alignment_trend': self._calculate_trend(self.team_buffer, 'alignment'),
            'recommendations': self._get_team_recommendations()
        }
    
    def _get_strategic_analysis(self) -> Dict[str, Any]:
        """Get strategic analysis"""
        decisions = self.decision_engine.get_decision_history(days=7)
        
        return {
            'recent_decisions': len(decisions),
            'decision_breakdown': self._analyze_decisions(decisions),
            'strategic_recommendations': self._get_strategic_recommendations()
        }
    
    def _get_alert_statistics(self) -> Dict[str, Any]:
        """Get alert statistics"""
        alerts = list(self.alerts_queue)
        
        priority_breakdown = defaultdict(int)
        category_breakdown = defaultdict(int)
        
        for alert_wrapper in alerts:
            alert = alert_wrapper['alert']
            priority_breakdown[alert.get('priority', 'unknown')] += 1
            category_breakdown[alert.get('category', 'unknown')] += 1
        
        return {
            'total_alerts': len(alerts),
            'priority_breakdown': dict(priority_breakdown),
            'category_breakdown': dict(category_breakdown),
            'unacknowledged': sum(1 for a in alerts if not a['acknowledged'])
        }
    
    def _get_decision_analytics(self) -> Dict[str, Any]:
        """Get decision analytics"""
        analytics = self.decision_engine.get_decision_analytics()
        recent = self.decision_engine.get_decision_history(days=7)
        
        return {
            'analytics': analytics,
            'recent_decisions': [d.to_dict() for d in recent[:10]],
            'automation_rate': analytics.get('automation_rate', 0),
            'success_rate': analytics.get('success_rate', 0)
        }
    
    def _get_consciousness_data(self) -> Dict[str, Any]:
        """Get ANONOVA consciousness data"""
        if 'anonova_tracker' in self._get_brain().modules:
            anonova = self._get_brain().modules['anonova_tracker']
            report = anonova.generate_consciousness_report()
            
            return {
                'current_state': report.get('current_state', {}),
                'evolution_summary': report.get('evolution_summary', {}),
                'interaction_analysis': report.get('interaction_analysis', {}),
                'growth_trajectory': report.get('growth_trajectory', [])
            }
        
        return {'error': 'ANONOVA tracker not available'}
    
    def _calculate_trend(self, buffer: deque, metric_type: str) -> List[Dict[str, Any]]:
        """Calculate trend data from buffer"""
        trend_data = []
        
        for record in list(buffer)[-20:]:  # Last 20 points
            trend_data.append({
                'timestamp': record['timestamp'].isoformat(),
                'value': record['value']
            })
        
        return trend_data
    
    def _calculate_financial_projections(self) -> Dict[str, Any]:
        """Calculate financial projections"""
        # Simple projection based on current metrics
        burn_rate = self.metrics['burn_rate'].value
        balance = self.metrics['total_balance'].value
        
        if isinstance(burn_rate, (int, float)) and isinstance(balance, (int, float)):
            months_runway = balance / burn_rate if burn_rate > 0 else 999
            
            return {
                'months_runway': months_runway,
                'projected_depletion': (datetime.now() + timedelta(days=months_runway * 30)).isoformat() if months_runway < 999 else None,
                'required_revenue': burn_rate * 0.8,  # 80% of burn to break even
                'recommended_raise': burn_rate * 18  # 18 months runway
            }
        
        return {}
    
    def _calculate_task_metrics(self) -> Dict[str, Any]:
        """Calculate task-related metrics"""
        # Would integrate with task manager
        return {
            'completion_rate': 0.75,
            'average_completion_time': '3.2 days',
            'overdue_tasks': 5
        }
    
    def _calculate_order_metrics(self) -> Dict[str, Any]:
        """Calculate order metrics"""
        # Would integrate with order fulfillment
        return {
            'fulfillment_rate': 0.92,
            'average_fulfillment_time': '2.1 days',
            'pending_orders': self.metrics['pending_orders'].value
        }
    
    def _calculate_performance_metrics(self) -> Dict[str, Any]:
        """Calculate system performance metrics"""
        return {
            'uptime': '99.9%',
            'response_time': '145ms',
            'error_rate': '0.02%'
        }
    
    def _get_team_energy_distribution(self) -> Dict[str, Any]:
        """Get team energy distribution"""
        # Would integrate with team mediator
        return {
            'high': 2,
            'moderate': 1,
            'low': 0,
            'depleted': 0
        }
    
    def _get_team_recommendations(self) -> List[str]:
        """Get team-related recommendations"""
        recommendations = []
        
        alignment = self.metrics['team_alignment'].value
        if isinstance(alignment, str) and float(alignment.rstrip('%')) < 70:
            recommendations.append("Schedule team alignment session")
            recommendations.append("Review and clarify strategic priorities")
        
        return recommendations
    
    def _analyze_decisions(self, decisions: List[Any]) -> Dict[str, Any]:
        """Analyze decision patterns"""
        type_breakdown = defaultdict(int)
        confidence_breakdown = defaultdict(int)
        
        for decision in decisions:
            type_breakdown[decision.type.value] += 1
            confidence_breakdown[decision.confidence.value] += 1
        
        return {
            'by_type': dict(type_breakdown),
            'by_confidence': dict(confidence_breakdown),
            'automated': sum(1 for d in decisions if d.automated),
            'executed': sum(1 for d in decisions if d.executed)
        }
    
    def _get_strategic_recommendations(self) -> List[str]:
        """Get strategic recommendations"""
        recommendations = []
        
        # Based on current metrics
        if self.metrics['runway_days'].status == 'critical':
            recommendations.append("Initiate emergency fundraising")
        
        if self.metrics['strategic_drift'].value > 30:
            recommendations.append("Strategic realignment session needed")
        
        return recommendations
    
    def export_executive_report(self, format: str = 'json') -> str:
        """Export comprehensive executive report"""
        report = {
            'generated_at': datetime.now().isoformat(),
            'executive_summary': self._get_executive_summary(),
            'metrics': {name: metric.to_dict() for name, metric in self.metrics.items()},
            'financial': self._get_financial_details(),
            'operations': self._get_operational_details(),
            'team': self._get_team_details(),
            'strategic': self._get_strategic_analysis(),
            'alerts': self._get_alert_statistics(),
            'decisions': self._get_decision_analytics(),
            'consciousness': self._get_consciousness_data()
        }
        
        if format == 'json':
            return json.dumps(report, indent=2)
        # Could add other formats (PDF, HTML, etc.)
        
        return json.dumps(report)

# Singleton instance
_dashboard_instance = None

def get_executive_dashboard() -> ExecutiveDashboard:
    """Get singleton dashboard instance"""
    global _dashboard_instance
    if _dashboard_instance is None:
        _dashboard_instance = ExecutiveDashboard()
    return _dashboard_instance

# Example usage
async def test_dashboard():
    """Test the executive dashboard"""
    dashboard = get_executive_dashboard()
    
    # Start monitoring in background
    monitor_task = asyncio.create_task(dashboard.start_monitoring())
    
    # Wait a bit for initial data
    await asyncio.sleep(2)
    
    # Get overview
    overview = dashboard.get_dashboard_view(DashboardView.OVERVIEW)
    print("\n🎯 Executive Dashboard Overview")
    print(f"Status: {overview['summary']['overall_status']}")
    print(f"Message: {overview['summary']['status_message']}")
    
    print("\nKey Insights:")
    for insight in overview['summary']['key_insights']:
        print(f"  • {insight}")
    
    # Test executive command
    print("\n💬 Testing Executive Command...")
    response = await dashboard.process_executive_command("What's our financial status?")
    print(f"Response: {response.get('response', 'No response')}")
    
    # Get different views
    print("\n📊 Financial View:")
    financial = dashboard.get_dashboard_view(DashboardView.FINANCIAL)
    print(f"Projections: {financial.get('financial_details', {}).get('projections', {})}")
    
    # Export report
    print("\n📄 Exporting Executive Report...")
    report = dashboard.export_executive_report()
    print(f"Report size: {len(report)} bytes")
    
    # Cancel monitoring
    monitor_task.cancel()

if __name__ == "__main__":
    asyncio.run(test_dashboard()) 