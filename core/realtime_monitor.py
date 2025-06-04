"""
NovaOps Real-Time Monitor - Executive Intelligence & Alert System
Provides continuous monitoring, anomaly detection, and intelligent alerting
"""

import asyncio
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Callable, Union
from dataclasses import dataclass, asdict, field
from enum import Enum
from pathlib import Path
import statistics
import threading
from collections import deque, defaultdict
import time

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('novaops.realtime_monitor')

class EventPriority(Enum):
    CRITICAL = "critical"      # Immediate executive attention required
    HIGH = "high"             # Important, needs attention soon
    MEDIUM = "medium"         # Notable, should be reviewed
    LOW = "low"              # Informational
    DEBUG = "debug"          # Development/debugging info

class EventCategory(Enum):
    FINANCIAL = "financial"
    SECURITY = "security"
    PERFORMANCE = "performance"
    TEAM = "team"
    CUSTOMER = "customer"
    SYSTEM = "system"
    STRATEGIC = "strategic"
    SPIRITUAL = "spiritual"
    COMPLIANCE = "compliance"
    OPPORTUNITY = "opportunity"

class AlertChannel(Enum):
    DISCORD = "discord"
    EMAIL = "email"
    SMS = "sms"
    WEBHOOK = "webhook"
    DASHBOARD = "dashboard"
    ALL = "all"

@dataclass
class MonitoringEvent:
    """Real-time event that NovaOps tracks"""
    id: str
    timestamp: datetime
    category: EventCategory
    priority: EventPriority
    title: str
    description: str
    source_module: str
    metrics: Dict[str, Any] = field(default_factory=dict)
    context: Dict[str, Any] = field(default_factory=dict)
    recommendations: List[str] = field(default_factory=list)
    alert_sent: bool = False
    alert_channels: List[AlertChannel] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        data['category'] = self.category.value
        data['priority'] = self.priority.value
        data['alert_channels'] = [ch.value for ch in self.alert_channels]
        return data

@dataclass
class MetricThreshold:
    """Threshold configuration for metrics"""
    metric_name: str
    warning_threshold: float
    critical_threshold: float
    comparison: str = "greater"  # greater, less, equal
    window_minutes: int = 5
    consecutive_violations: int = 1

@dataclass
class PatternDetector:
    """Pattern detection configuration"""
    name: str
    pattern_type: str  # anomaly, trend, correlation
    lookback_hours: int
    sensitivity: float = 0.8
    min_data_points: int = 10

class RealtimeMonitor:
    """Core real-time monitoring and alerting system"""
    
    def __init__(self):
        # Event storage
        self.events: deque = deque(maxlen=10000)  # Keep last 10k events
        self.metrics_buffer: Dict[str, deque] = defaultdict(lambda: deque(maxlen=1000))
        
        # Configuration
        self.thresholds: Dict[str, MetricThreshold] = {}
        self.pattern_detectors: Dict[str, PatternDetector] = {}
        self.alert_rules: Dict[str, Callable] = {}
        
        # State tracking
        self.active_alerts: Dict[str, MonitoringEvent] = {}
        self.metric_baselines: Dict[str, Dict[str, float]] = {}
        self.anomaly_scores: Dict[str, float] = {}
        
        # Storage
        self.data_dir = Path("data/monitoring")
        self.events_file = self.data_dir / "events.json"
        self.alerts_file = self.data_dir / "active_alerts.json"
        self.metrics_file = self.data_dir / "metrics.json"
        
        # Monitoring thread
        self.monitoring_active = False
        self.monitor_thread = None
        
        # Alert callbacks
        self.alert_callbacks: Dict[AlertChannel, List[Callable]] = defaultdict(list)
        
        # Initialize
        self._init_storage()
        self._setup_default_thresholds()
        self._setup_pattern_detectors()
        
        logger.info("RealtimeMonitor initialized - Executive oversight active")
    
    def _init_storage(self):
        """Initialize storage directories"""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        # Load recent events if they exist
        if self.events_file.exists():
            try:
                with open(self.events_file, 'r') as f:
                    events_data = json.load(f)
                    for event_data in events_data[-1000:]:  # Load last 1000
                        event_data['timestamp'] = datetime.fromisoformat(event_data['timestamp'])
                        event_data['category'] = EventCategory(event_data['category'])
                        event_data['priority'] = EventPriority(event_data['priority'])
                        event_data['alert_channels'] = [AlertChannel(ch) for ch in event_data['alert_channels']]
                        self.events.append(MonitoringEvent(**event_data))
            except Exception as e:
                logger.error(f"Failed to load events history: {e}")
    
    def _setup_default_thresholds(self):
        """Setup default monitoring thresholds"""
        # Financial thresholds
        self.add_threshold("burn_rate", 250000, 300000, "greater")  # Monthly burn rate
        self.add_threshold("runway_days", 180, 90, "less")  # Days of runway
        self.add_threshold("cash_balance", 30000, 20000, "less")  # Cash balance
        
        # Performance thresholds
        self.add_threshold("api_response_time", 1000, 2000, "greater")  # ms
        self.add_threshold("error_rate", 0.05, 0.10, "greater")  # 5%, 10%
        self.add_threshold("system_memory", 80, 90, "greater")  # percentage
        
        # Team thresholds
        self.add_threshold("team_alignment", 0.7, 0.5, "less")  # alignment score
        self.add_threshold("team_energy", 0.5, 0.3, "less")  # average energy
        
        # Customer thresholds
        self.add_threshold("pending_orders", 50, 100, "greater")
        self.add_threshold("support_response_time", 4, 8, "greater")  # hours
        
        # Strategic thresholds
        self.add_threshold("strategic_drift", 0.3, 0.5, "greater")
        self.add_threshold("milestone_delay", 7, 14, "greater")  # days
    
    def _setup_pattern_detectors(self):
        """Setup pattern detection algorithms"""
        # Anomaly detectors
        self.add_pattern_detector("revenue_anomaly", "anomaly", 168)  # 7 days
        self.add_pattern_detector("traffic_anomaly", "anomaly", 24)
        self.add_pattern_detector("error_spike", "anomaly", 6, sensitivity=0.9)
        
        # Trend detectors
        self.add_pattern_detector("growth_trend", "trend", 720)  # 30 days
        self.add_pattern_detector("churn_trend", "trend", 168)
        
        # Correlation detectors
        self.add_pattern_detector("deploy_impact", "correlation", 12)
        self.add_pattern_detector("marketing_roi", "correlation", 168)
    
    def add_threshold(self, metric_name: str, warning: float, critical: float, 
                     comparison: str = "greater", window: int = 5):
        """Add a metric threshold"""
        self.thresholds[metric_name] = MetricThreshold(
            metric_name=metric_name,
            warning_threshold=warning,
            critical_threshold=critical,
            comparison=comparison,
            window_minutes=window
        )
    
    def add_pattern_detector(self, name: str, pattern_type: str, 
                           lookback_hours: int, sensitivity: float = 0.8):
        """Add a pattern detector"""
        self.pattern_detectors[name] = PatternDetector(
            name=name,
            pattern_type=pattern_type,
            lookback_hours=lookback_hours,
            sensitivity=sensitivity
        )
    
    def record_metric(self, metric_name: str, value: float, 
                     tags: Optional[Dict[str, str]] = None):
        """Record a metric value"""
        metric_data = {
            'timestamp': datetime.now(),
            'value': value,
            'tags': tags or {}
        }
        
        self.metrics_buffer[metric_name].append(metric_data)
        
        # Check thresholds
        if metric_name in self.thresholds:
            self._check_threshold(metric_name, value)
        
        # Update baselines periodically
        if len(self.metrics_buffer[metric_name]) % 100 == 0:
            self._update_baseline(metric_name)
    
    def _check_threshold(self, metric_name: str, value: float):
        """Check if metric violates thresholds"""
        threshold = self.thresholds[metric_name]
        
        # Determine if threshold is violated
        violated = False
        severity = None
        
        if threshold.comparison == "greater":
            if value > threshold.critical_threshold:
                violated = True
                severity = EventPriority.CRITICAL
            elif value > threshold.warning_threshold:
                violated = True
                severity = EventPriority.HIGH
        else:  # less
            if value < threshold.critical_threshold:
                violated = True
                severity = EventPriority.CRITICAL
            elif value < threshold.warning_threshold:
                violated = True
                severity = EventPriority.HIGH
        
        if violated and severity:
            # Create alert event
            event = MonitoringEvent(
                id=f"evt_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(self.events)}",
                timestamp=datetime.now(),
                category=self._determine_category(metric_name),
                priority=severity,
                title=f"{metric_name.replace('_', ' ').title()} Threshold Exceeded",
                description=f"{metric_name} is {value:.2f} (threshold: {threshold.warning_threshold})",
                source_module="realtime_monitor",
                metrics={metric_name: value},
                context={'threshold': threshold.to_dict() if hasattr(threshold, 'to_dict') else str(threshold)},
                recommendations=self._generate_recommendations(metric_name, value)
            )
            
            self.create_event(event)
    
    def _determine_category(self, metric_name: str) -> EventCategory:
        """Determine event category from metric name"""
        if any(word in metric_name for word in ['burn', 'cash', 'revenue', 'expense']):
            return EventCategory.FINANCIAL
        elif any(word in metric_name for word in ['error', 'memory', 'cpu', 'response']):
            return EventCategory.PERFORMANCE
        elif any(word in metric_name for word in ['team', 'alignment', 'energy']):
            return EventCategory.TEAM
        elif any(word in metric_name for word in ['order', 'customer', 'support']):
            return EventCategory.CUSTOMER
        elif any(word in metric_name for word in ['strategic', 'milestone', 'drift']):
            return EventCategory.STRATEGIC
        else:
            return EventCategory.SYSTEM
    
    def _generate_recommendations(self, metric_name: str, value: float) -> List[str]:
        """Generate intelligent recommendations based on metric violations"""
        recommendations = []
        
        if metric_name == "burn_rate" and value > 250000:
            recommendations.extend([
                "Review and reduce non-essential expenses",
                "Accelerate revenue-generating initiatives",
                "Consider fundraising timeline adjustment"
            ])
        elif metric_name == "runway_days" and value < 180:
            recommendations.extend([
                "Initiate investor outreach immediately",
                "Prepare financial projections and pitch deck",
                "Implement cost reduction measures"
            ])
        elif metric_name == "team_alignment" and value < 0.7:
            recommendations.extend([
                "Schedule emergency team sync meeting",
                "Review and clarify strategic priorities",
                "Address any team conflicts or concerns"
            ])
        elif metric_name == "error_rate" and value > 0.05:
            recommendations.extend([
                "Review recent deployments for issues",
                "Increase monitoring and logging",
                "Consider rollback if error spike is recent"
            ])
        
        return recommendations
    
    def create_event(self, event: MonitoringEvent):
        """Create and process a monitoring event"""
        # Add to events
        self.events.append(event)
        
        # Determine if alert should be sent
        if event.priority in [EventPriority.CRITICAL, EventPriority.HIGH]:
            self._trigger_alert(event)
        
        # Save event
        self._save_events()
        
        # Log event
        log_func = logger.critical if event.priority == EventPriority.CRITICAL else logger.warning
        log_func(f"[{event.category.value}] {event.title}")
    
    def _trigger_alert(self, event: MonitoringEvent):
        """Trigger alerts through configured channels"""
        # Determine alert channels based on priority
        if event.priority == EventPriority.CRITICAL:
            channels = [AlertChannel.ALL]
        else:
            channels = [AlertChannel.DISCORD, AlertChannel.DASHBOARD]
        
        event.alert_channels = channels
        event.alert_sent = True
        
        # Store in active alerts
        self.active_alerts[event.id] = event
        
        # Execute callbacks
        for channel in channels:
            if channel == AlertChannel.ALL:
                # Send to all channels
                for ch, callbacks in self.alert_callbacks.items():
                    for callback in callbacks:
                        try:
                            callback(event)
                        except Exception as e:
                            logger.error(f"Alert callback failed: {e}")
            else:
                # Send to specific channel
                for callback in self.alert_callbacks[channel]:
                    try:
                        callback(event)
                    except Exception as e:
                        logger.error(f"Alert callback failed: {e}")
    
    def register_alert_callback(self, channel: AlertChannel, callback: Callable):
        """Register a callback for alerts"""
        self.alert_callbacks[channel].append(callback)
    
    def _update_baseline(self, metric_name: str):
        """Update baseline statistics for anomaly detection"""
        if metric_name not in self.metrics_buffer:
            return
        
        values = [m['value'] for m in self.metrics_buffer[metric_name]]
        if len(values) < 10:
            return
        
        self.metric_baselines[metric_name] = {
            'mean': statistics.mean(values),
            'stdev': statistics.stdev(values) if len(values) > 1 else 0,
            'median': statistics.median(values),
            'p95': sorted(values)[int(len(values) * 0.95)],
            'updated': datetime.now()
        }
    
    def detect_anomalies(self, metric_name: str) -> Optional[float]:
        """Detect anomalies in metric using statistical methods"""
        if metric_name not in self.metric_baselines:
            return None
        
        baseline = self.metric_baselines[metric_name]
        recent_values = [m['value'] for m in list(self.metrics_buffer[metric_name])[-10:]]
        
        if not recent_values:
            return None
        
        current_value = recent_values[-1]
        
        # Z-score based anomaly detection
        if baseline['stdev'] > 0:
            z_score = abs((current_value - baseline['mean']) / baseline['stdev'])
            anomaly_score = min(z_score / 3.0, 1.0)  # Normalize to 0-1
            
            if anomaly_score > 0.8:
                event = MonitoringEvent(
                    id=f"anomaly_{datetime.now().strftime('%Y%m%d%H%M%S')}",
                    timestamp=datetime.now(),
                    category=self._determine_category(metric_name),
                    priority=EventPriority.HIGH if anomaly_score > 0.9 else EventPriority.MEDIUM,
                    title=f"Anomaly Detected: {metric_name}",
                    description=f"{metric_name} showing unusual pattern (score: {anomaly_score:.2f})",
                    source_module="anomaly_detector",
                    metrics={
                        metric_name: current_value,
                        'baseline_mean': baseline['mean'],
                        'anomaly_score': anomaly_score
                    }
                )
                self.create_event(event)
            
            return anomaly_score
        
        return None
    
    async def start_monitoring(self):
        """Start the monitoring loop"""
        self.monitoring_active = True
        
        while self.monitoring_active:
            try:
                # Run anomaly detection
                for metric_name in list(self.metrics_buffer.keys()):
                    self.detect_anomalies(metric_name)
                
                # Check pattern detectors
                for detector in self.pattern_detectors.values():
                    self._run_pattern_detector(detector)
                
                # Clean up old alerts
                self._cleanup_old_alerts()
                
                # Save state
                self._save_state()
                
                await asyncio.sleep(60)  # Run every minute
                
            except Exception as e:
                logger.error(f"Monitoring loop error: {e}")
                await asyncio.sleep(60)
    
    def _run_pattern_detector(self, detector: PatternDetector):
        """Run a pattern detection algorithm"""
        # Implementation would depend on pattern type
        # This is a placeholder for complex pattern detection
        pass
    
    def _cleanup_old_alerts(self):
        """Remove resolved or old alerts"""
        cutoff = datetime.now() - timedelta(hours=24)
        
        old_alerts = [
            alert_id for alert_id, alert in self.active_alerts.items()
            if alert.timestamp < cutoff
        ]
        
        for alert_id in old_alerts:
            del self.active_alerts[alert_id]
    
    def _save_events(self):
        """Save recent events to disk"""
        try:
            events_data = [event.to_dict() for event in list(self.events)[-1000:]]
            with open(self.events_file, 'w') as f:
                json.dump(events_data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save events: {e}")
    
    def _save_state(self):
        """Save monitoring state"""
        try:
            # Save active alerts
            alerts_data = {
                alert_id: alert.to_dict() 
                for alert_id, alert in self.active_alerts.items()
            }
            with open(self.alerts_file, 'w') as f:
                json.dump(alerts_data, f, indent=2)
            
            # Save recent metrics
            metrics_data = {}
            for metric_name, buffer in self.metrics_buffer.items():
                recent = list(buffer)[-100:]  # Last 100 values
                metrics_data[metric_name] = [
                    {
                        'timestamp': m['timestamp'].isoformat(),
                        'value': m['value'],
                        'tags': m['tags']
                    }
                    for m in recent
                ]
            with open(self.metrics_file, 'w') as f:
                json.dump(metrics_data, f, indent=2)
                
        except Exception as e:
            logger.error(f"Failed to save state: {e}")
    
    def get_dashboard_data(self) -> Dict[str, Any]:
        """Get data for executive dashboard"""
        return {
            'active_alerts': [alert.to_dict() for alert in self.active_alerts.values()],
            'recent_events': [event.to_dict() for event in list(self.events)[-50:]],
            'metrics_summary': {
                metric_name: {
                    'current': buffer[-1]['value'] if buffer else None,
                    'baseline': self.metric_baselines.get(metric_name, {})
                }
                for metric_name, buffer in self.metrics_buffer.items()
            },
            'system_status': self._calculate_system_status()
        }
    
    def _calculate_system_status(self) -> Dict[str, Any]:
        """Calculate overall system status"""
        critical_alerts = sum(1 for a in self.active_alerts.values() 
                            if a.priority == EventPriority.CRITICAL)
        high_alerts = sum(1 for a in self.active_alerts.values() 
                         if a.priority == EventPriority.HIGH)
        
        if critical_alerts > 0:
            status = "critical"
            health_score = 0.2
        elif high_alerts > 2:
            status = "warning"
            health_score = 0.5
        elif high_alerts > 0:
            status = "attention"
            health_score = 0.7
        else:
            status = "healthy"
            health_score = 0.9
        
        return {
            'status': status,
            'health_score': health_score,
            'critical_alerts': critical_alerts,
            'high_alerts': high_alerts,
            'last_updated': datetime.now().isoformat()
        }

# Singleton instance
_monitor_instance = None

def get_realtime_monitor() -> RealtimeMonitor:
    """Get singleton monitor instance"""
    global _monitor_instance
    if _monitor_instance is None:
        _monitor_instance = RealtimeMonitor()
    return _monitor_instance

# Example alert callback for Discord
async def discord_alert_callback(event: MonitoringEvent):
    """Send alert to Discord"""
    # This would integrate with the Discord bot
    logger.info(f"Would send to Discord: [{event.priority.value}] {event.title}")

# Test the monitor
async def test_monitor():
    """Test the monitoring system"""
    monitor = get_realtime_monitor()
    
    # Register test callback
    monitor.register_alert_callback(AlertChannel.DISCORD, discord_alert_callback)
    
    # Simulate some metrics
    monitor.record_metric("burn_rate", 280000)  # Will trigger warning
    monitor.record_metric("team_alignment", 0.45)  # Will trigger critical
    monitor.record_metric("error_rate", 0.02)  # Normal
    
    # Create a manual event
    event = MonitoringEvent(
        id="test_001",
        timestamp=datetime.now(),
        category=EventCategory.STRATEGIC,
        priority=EventPriority.HIGH,
        title="Strategic Review Required",
        description="Q2 milestones at risk due to resource constraints",
        source_module="strategic_advisor",
        recommendations=[
            "Review Q2 roadmap with team",
            "Identify critical path items",
            "Consider additional resources"
        ]
    )
    monitor.create_event(event)
    
    # Get dashboard data
    dashboard = monitor.get_dashboard_data()
    print(f"\n📊 System Status: {dashboard['system_status']['status']}")
    print(f"🚨 Active Alerts: {len(dashboard['active_alerts'])}")
    
    # Start monitoring (in production this would run continuously)
    # await monitor.start_monitoring()

if __name__ == "__main__":
    asyncio.run(test_monitor()) 