"""
NovaOps Diagnostics Engine - System health and ANONOVA behavior monitoring
Monitors all aspects of the MystiConnect ecosystem
"""

import os
import json
import logging
try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False
    # Create mock psutil functions
    class MockPsutil:
        @staticmethod
        def cpu_percent(interval=1):
            return 25.0
        
        @staticmethod
        def cpu_count():
            return 4
        
        @staticmethod
        def virtual_memory():
            class Memory:
                percent = 45.0
                total = 16 * 1024 * 1024 * 1024  # 16GB
                available = 8 * 1024 * 1024 * 1024  # 8GB
            return Memory()
        
        @staticmethod
        def disk_usage(path='/'):
            class Disk:
                percent = 60.0
                free = 100 * 1024 * 1024 * 1024  # 100GB
            return Disk()
        
        @staticmethod
        def net_io_counters():
            class NetIO:
                bytes_sent = 1000000
                bytes_recv = 2000000
            return NetIO()
    
    psutil = MockPsutil()
import platform
import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Union, Callable
from dataclasses import dataclass, asdict
from enum import Enum
from pathlib import Path
import time
import traceback
from collections import deque
import statistics
import uuid

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('novaops.diagnostics_engine')

# Health status levels
class HealthStatus(Enum):
    HEALTHY = "healthy"
    WARNING = "warning"
    CRITICAL = "critical"
    UNKNOWN = "unknown"

# Component types
class ComponentType(Enum):
    API = "api"
    DATABASE = "database"
    SERVICE = "service"
    INTEGRATION = "integration"
    AI_MODEL = "ai_model"
    DISCORD_BOT = "discord_bot"
    SCHEDULER = "scheduler"

# Metric types
class MetricType(Enum):
    LATENCY = "latency"
    ERROR_RATE = "error_rate"
    THROUGHPUT = "throughput"
    MEMORY_USAGE = "memory_usage"
    CPU_USAGE = "cpu_usage"
    DISK_USAGE = "disk_usage"
    ACTIVE_USERS = "active_users"
    AI_TOKENS = "ai_tokens"

@dataclass
class HealthCheck:
    """Health check result model"""
    component: str
    type: ComponentType
    status: HealthStatus
    message: str
    timestamp: datetime
    response_time_ms: Optional[float] = None
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['type'] = self.type.value
        data['status'] = self.status.value
        data['timestamp'] = self.timestamp.isoformat()
        return data

@dataclass
class Metric:
    """System metric model"""
    name: str
    type: MetricType
    value: float
    unit: str
    timestamp: datetime
    component: Optional[str] = None
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['type'] = self.type.value
        data['timestamp'] = self.timestamp.isoformat()
        return data

@dataclass
class AnonovaEvent:
    """ANONOVA behavior tracking event"""
    event_type: str
    user_id: str
    timestamp: datetime
    duration_ms: Optional[float] = None
    success: bool = True
    error: Optional[str] = None
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        return data

class DiagnosticsEngine:
    """Main diagnostics and monitoring engine"""
    
    def __init__(self):
        self.health_checks: deque = deque(maxlen=10000)
        self.metrics: deque = deque(maxlen=100000)
        self.anonova_events: deque = deque(maxlen=50000)
        self.alerts: List[Dict[str, Any]] = []
        
        # Component registrations
        self.components: Dict[str, Dict[str, Any]] = {}
        self.health_check_callbacks: Dict[str, Callable] = {}
        
        # Storage
        self.data_dir = Path("data/diagnostics")
        self.health_file = self.data_dir / "health_history.json"
        self.metrics_file = self.data_dir / "metrics_history.json"
        self.anonova_file = self.data_dir / "anonova_events.json"
        
        # Thresholds
        self.thresholds = {
            'cpu_usage_warning': 70,
            'cpu_usage_critical': 90,
            'memory_usage_warning': 70,
            'memory_usage_critical': 85,
            'disk_usage_warning': 80,
            'disk_usage_critical': 95,
            'error_rate_warning': 0.05,
            'error_rate_critical': 0.10,
            'latency_warning_ms': 1000,
            'latency_critical_ms': 3000,
            'component_error_threshold': 3,  # Number of errors before marking component as unhealthy
            'component_latency_threshold': 5000,  # ms
            'memory_leak_threshold': 0.1,  # 10% growth rate
            'connection_failure_threshold': 3  # Number of failures before alert
        }
        
        # Alert handlers
        self.alert_handlers: Dict[str, List[Callable]] = {}
        self.alert_history: deque = deque(maxlen=1000)
        self.alert_aggregation_window = 300  # 5 minutes
        self.alert_cooldown = {}  # alert_type -> last alert time
        
        # Component health history
        self.component_health_history: Dict[str, deque] = {}
        self.component_error_counts: Dict[str, int] = {}
        self.component_latency_history: Dict[str, deque] = {}
        
        # Memory tracking
        self.memory_snapshots: deque = deque(maxlen=100)
        self.last_memory_snapshot_time = datetime.now()
        self.memory_snapshot_interval = 300  # 5 minutes
        
        # Connection tracking
        self.connection_failures: Dict[str, List[datetime]] = {}
        
        # Initialize
        self._init_storage()
        self._register_default_components()
        
        # Start background monitoring
        self.monitoring_task = None
        
        if not PSUTIL_AVAILABLE:
            logger.warning("psutil not installed - using mock system metrics. Install with: pip install psutil")
        
        logger.info("DiagnosticsEngine initialized")
    
    def _init_storage(self):
        """Initialize storage directories"""
        self.data_dir.mkdir(parents=True, exist_ok=True)
    
    def _register_default_components(self):
        """Register default system components"""
        # System components
        self.register_component("system_cpu", ComponentType.SERVICE, {
            "description": "CPU usage monitoring"
        })
        self.register_component("system_memory", ComponentType.SERVICE, {
            "description": "Memory usage monitoring"
        })
        self.register_component("system_disk", ComponentType.SERVICE, {
            "description": "Disk usage monitoring"
        })
        
        # Core services
        self.register_component("task_manager", ComponentType.SERVICE, {
            "description": "Task management system"
        })
        self.register_component("finance_controller", ComponentType.SERVICE, {
            "description": "Financial operations"
        })
        
        # External integrations
        self.register_component("supabase", ComponentType.DATABASE, {
            "description": "Supabase database"
        })
        self.register_component("plaid", ComponentType.INTEGRATION, {
            "description": "Plaid banking API"
        })
        self.register_component("openai", ComponentType.AI_MODEL, {
            "description": "OpenAI API"
        })
    
    def register_component(self, name: str, type: ComponentType, 
                          metadata: Optional[Dict[str, Any]] = None):
        """Register a component for monitoring"""
        self.components[name] = {
            'type': type,
            'metadata': metadata or {},
            'registered_at': datetime.now()
        }
        logger.info(f"Registered component: {name} ({type.value})")
    
    def register_health_check(self, component: str, callback: Callable):
        """Register a custom health check callback"""
        self.health_check_callbacks[component] = callback
        logger.info(f"Registered health check for: {component}")
    
    async def perform_health_check(self, component: str) -> HealthCheck:
        """Perform health check on a component"""
        start_time = time.time()
        
        try:
            # Use custom callback if registered
            if component in self.health_check_callbacks:
                result = await self._run_callback(self.health_check_callbacks[component])
                status = HealthStatus(result.get('status', 'healthy'))
                message = result.get('message', 'OK')
            else:
                # Default health checks
                if component == "system_cpu":
                    cpu_percent = psutil.cpu_percent(interval=1)
                    if cpu_percent > self.thresholds['cpu_usage_critical']:
                        status = HealthStatus.CRITICAL
                        message = f"CPU usage critical: {cpu_percent}%"
                    elif cpu_percent > self.thresholds['cpu_usage_warning']:
                        status = HealthStatus.WARNING
                        message = f"CPU usage high: {cpu_percent}%"
                    else:
                        status = HealthStatus.HEALTHY
                        message = f"CPU usage normal: {cpu_percent}%"
                
                elif component == "system_memory":
                    memory = psutil.virtual_memory()
                    if memory.percent > self.thresholds['memory_usage_critical']:
                        status = HealthStatus.CRITICAL
                        message = f"Memory usage critical: {memory.percent}%"
                    elif memory.percent > self.thresholds['memory_usage_warning']:
                        status = HealthStatus.WARNING
                        message = f"Memory usage high: {memory.percent}%"
                    else:
                        status = HealthStatus.HEALTHY
                        message = f"Memory usage normal: {memory.percent}%"
                
                elif component == "system_disk":
                    disk = psutil.disk_usage('/')
                    if disk.percent > self.thresholds['disk_usage_critical']:
                        status = HealthStatus.CRITICAL
                        message = f"Disk usage critical: {disk.percent}%"
                    elif disk.percent > self.thresholds['disk_usage_warning']:
                        status = HealthStatus.WARNING
                        message = f"Disk usage high: {disk.percent}%"
                    else:
                        status = HealthStatus.HEALTHY
                        message = f"Disk usage normal: {disk.percent}%"
                
                else:
                    # Generic component check
                    status = HealthStatus.UNKNOWN
                    message = "No health check configured"
            
            response_time = (time.time() - start_time) * 1000
            
        except Exception as e:
            status = HealthStatus.CRITICAL
            message = f"Health check failed: {str(e)}"
            response_time = (time.time() - start_time) * 1000
            logger.error(f"Health check error for {component}: {e}")
        
        # Create health check result
        health_check = HealthCheck(
            component=component,
            type=self.components.get(component, {}).get('type', ComponentType.SERVICE),
            status=status,
            message=message,
            timestamp=datetime.now(),
            response_time_ms=response_time
        )
        
        # Store result
        self.health_checks.append(health_check)
        
        # Check for alerts
        if status in [HealthStatus.WARNING, HealthStatus.CRITICAL]:
            self._create_alert(component, status, message)
        
        return health_check
    
    async def _run_callback(self, callback: Callable) -> Dict[str, Any]:
        """Run a health check callback"""
        if asyncio.iscoroutinefunction(callback):
            return await callback()
        else:
            return callback()
    
    def record_metric(self, name: str, type: MetricType, value: float, 
                     unit: str = "", component: Optional[str] = None,
                     metadata: Optional[Dict[str, Any]] = None):
        """Record a system metric"""
        metric = Metric(
            name=name,
            type=type,
            value=value,
            unit=unit,
            timestamp=datetime.now(),
            component=component,
            metadata=metadata
        )
        
        self.metrics.append(metric)
        
        # Check thresholds
        self._check_metric_thresholds(metric)
    
    def _check_metric_thresholds(self, metric: Metric):
        """Check if metric exceeds thresholds"""
        if metric.type == MetricType.ERROR_RATE:
            if metric.value > self.thresholds['error_rate_critical']:
                self._create_alert(metric.component or "system", 
                                 HealthStatus.CRITICAL,
                                 f"Error rate critical: {metric.value:.2%}")
            elif metric.value > self.thresholds['error_rate_warning']:
                self._create_alert(metric.component or "system",
                                 HealthStatus.WARNING,
                                 f"Error rate high: {metric.value:.2%}")
        
        elif metric.type == MetricType.LATENCY:
            if metric.value > self.thresholds['latency_critical_ms']:
                self._create_alert(metric.component or "system",
                                 HealthStatus.CRITICAL,
                                 f"Latency critical: {metric.value}ms")
            elif metric.value > self.thresholds['latency_warning_ms']:
                self._create_alert(metric.component or "system",
                                 HealthStatus.WARNING,
                                 f"Latency high: {metric.value}ms")
    
    def track_anonova_event(self, event_type: str, user_id: str,
                           duration_ms: Optional[float] = None,
                           success: bool = True,
                           error: Optional[str] = None,
                           metadata: Optional[Dict[str, Any]] = None):
        """Track ANONOVA behavior event"""
        event = AnonovaEvent(
            event_type=event_type,
            user_id=user_id,
            timestamp=datetime.now(),
            duration_ms=duration_ms,
            success=success,
            error=error,
            metadata=metadata
        )
        
        self.anonova_events.append(event)
        
        # Track error rate
        if not success:
            self.record_metric(
                name=f"anonova_{event_type}_errors",
                type=MetricType.ERROR_RATE,
                value=1,
                unit="errors",
                component="anonova",
                metadata={'user_id': user_id, 'error': error}
            )
    
    def register_alert_handler(self, alert_type: str, handler: Callable) -> None:
        """Register a handler for specific alert types"""
        if alert_type not in self.alert_handlers:
            self.alert_handlers[alert_type] = []
        self.alert_handlers[alert_type].append(handler)

    def _create_alert(self, component: str, status: HealthStatus, message: str, 
                     alert_type: str = "system", data: Optional[Dict[str, Any]] = None) -> None:
        """Create and process an alert"""
        now = datetime.now()
        
        # Check alert cooldown
        cooldown_key = f"{alert_type}:{component}"
        if cooldown_key in self.alert_cooldown:
            last_alert = self.alert_cooldown[cooldown_key]
            if (now - last_alert).total_seconds() < self.alert_aggregation_window:
                return
        
        alert = {
            'id': str(uuid.uuid4()),
            'timestamp': now.isoformat(),
            'component': component,
            'status': status.value,
            'message': message,
            'type': alert_type,
            'acknowledged': False,
            'data': data or {}
        }
        
        # Store alert
        self.alerts.append(alert)
        self.alert_history.append(alert)
        self.alert_cooldown[cooldown_key] = now
        
        # Notify handlers
        if alert_type in self.alert_handlers:
            for handler in self.alert_handlers[alert_type]:
                try:
                    handler(alert)
                except Exception as e:
                    logger.error(f"Error in alert handler: {e}")

    async def _track_component_health(self, component: str, health_check: HealthCheck) -> None:
        """Track component health over time"""
        if component not in self.component_health_history:
            self.component_health_history[component] = deque(maxlen=100)
            self.component_error_counts[component] = 0
            self.component_latency_history[component] = deque(maxlen=100)
        
        self.component_health_history[component].append(health_check)
        self.component_latency_history[component].append(health_check.response_time_ms)
        
        # Update error count
        if health_check.status in [HealthStatus.WARNING, HealthStatus.CRITICAL]:
            self.component_error_counts[component] += 1
        else:
            self.component_error_counts[component] = max(0, self.component_error_counts[component] - 1)
        
        # Check for persistent issues
        if self.component_error_counts[component] >= self.thresholds['component_error_threshold']:
            self._create_alert(
                component=component,
                status=HealthStatus.CRITICAL,
                message=f"Component {component} has persistent health issues",
                alert_type="component_health",
                data={'error_count': self.component_error_counts[component]}
            )
        
        # Check latency trends
        recent_latency = list(self.component_latency_history[component])
        if len(recent_latency) >= 5:
            avg_latency = sum(recent_latency[-5:]) / 5
            if avg_latency > self.thresholds['component_latency_threshold']:
                self._create_alert(
                    component=component,
                    status=HealthStatus.WARNING,
                    message=f"Component {component} showing high latency",
                    alert_type="component_latency",
                    data={'avg_latency': avg_latency}
                )

    async def _track_memory_usage(self) -> None:
        """Track memory usage over time to detect leaks"""
        now = datetime.now()
        if (now - self.last_memory_snapshot_time).total_seconds() >= self.memory_snapshot_interval:
            memory = psutil.virtual_memory()
            snapshot = {
                'timestamp': now,
                'used_percent': memory.percent,
                'available': memory.available,
                'total': memory.total
            }
            self.memory_snapshots.append(snapshot)
            self.last_memory_snapshot_time = now
            
            # Analyze for memory leaks
            if len(self.memory_snapshots) >= 3:
                recent_snapshots = list(self.memory_snapshots)[-3:]
                growth_rate = (recent_snapshots[-1]['used_percent'] - recent_snapshots[0]['used_percent']) / 2
                if growth_rate > self.thresholds['memory_leak_threshold']:
                    self._create_alert(
                        component="system",
                        status=HealthStatus.WARNING,
                        message="Potential memory leak detected",
                        alert_type="memory_leak",
                        data={'growth_rate': growth_rate}
                    )

    def record_connection_failure(self, component: str) -> None:
        """Record a connection failure for tracking"""
        if component not in self.connection_failures:
            self.connection_failures[component] = []
        
        now = datetime.now()
        self.connection_failures[component].append(now)
        
        # Clean old failures
        cutoff = now - timedelta(minutes=5)
        self.connection_failures[component] = [
            t for t in self.connection_failures[component] if t > cutoff
        ]
        
        # Check threshold
        if len(self.connection_failures[component]) >= self.thresholds['connection_failure_threshold']:
            self._create_alert(
                component=component,
                status=HealthStatus.CRITICAL,
                message=f"Multiple connection failures detected for {component}",
                alert_type="connection_failure",
                data={'failure_count': len(self.connection_failures[component])}
            )

    async def start_monitoring(self, interval_seconds: int = 60):
        """Start background monitoring"""
        logger.info(f"Starting diagnostic monitoring (interval: {interval_seconds}s)")
        
        while True:
            try:
                # Perform health checks on all components
                for component in self.components:
                    health_check = await self.perform_health_check(component)
                    await self._track_component_health(component, health_check)
                
                # Collect system metrics
                self._collect_system_metrics()
                
                # Track memory usage
                await self._track_memory_usage()
                
                # Save snapshots
                self._save_snapshot()
                
                await asyncio.sleep(interval_seconds)
                
            except Exception as e:
                logger.error(f"Monitoring error: {e}")
                await asyncio.sleep(interval_seconds)
    
    def _collect_system_metrics(self):
        """Collect system-wide metrics"""
        # CPU metrics
        cpu_percent = psutil.cpu_percent(interval=1)
        self.record_metric("cpu_usage", MetricType.CPU_USAGE, 
                          cpu_percent, "%", "system")
        
        # Memory metrics
        memory = psutil.virtual_memory()
        self.record_metric("memory_usage", MetricType.MEMORY_USAGE,
                          memory.percent, "%", "system")
        self.record_metric("memory_available", MetricType.MEMORY_USAGE,
                          memory.available / (1024**3), "GB", "system")
        
        # Disk metrics
        disk = psutil.disk_usage('/')
        self.record_metric("disk_usage", MetricType.DISK_USAGE,
                          disk.percent, "%", "system")
        self.record_metric("disk_free", MetricType.DISK_USAGE,
                          disk.free / (1024**3), "GB", "system")
        
        # Network metrics (if available)
        try:
            net_io = psutil.net_io_counters()
            self.record_metric("network_bytes_sent", MetricType.THROUGHPUT,
                              net_io.bytes_sent, "bytes", "network")
            self.record_metric("network_bytes_recv", MetricType.THROUGHPUT,
                              net_io.bytes_recv, "bytes", "network")
        except:
            pass
    
    def get_system_summary(self) -> Dict[str, Any]:
        """Get comprehensive system summary"""
        # Recent health checks by component
        recent_health = {}
        for check in reversed(self.health_checks):
            if check.component not in recent_health:
                recent_health[check.component] = check.to_dict()
        
        # Calculate metric averages
        metric_summary = self._calculate_metric_summary()
        
        # ANONOVA behavior summary
        anonova_summary = self._calculate_anonova_summary()
        
        # System info
        system_info = {
            'platform': platform.platform(),
            'python_version': platform.python_version(),
            'cpu_count': psutil.cpu_count(),
            'total_memory_gb': psutil.virtual_memory().total / (1024**3)
        }
        
        return {
            'timestamp': datetime.now().isoformat(),
            'system_info': system_info,
            'health_status': recent_health,
            'metrics_summary': metric_summary,
            'anonova_summary': anonova_summary,
            'active_alerts': self.get_active_alerts(),
            'components_registered': len(self.components)
        }
    
    def _calculate_metric_summary(self) -> Dict[str, Any]:
        """Calculate metric summaries"""
        summary = {}
        
        # Group metrics by type
        metric_groups = {}
        for metric in self.metrics:
            key = f"{metric.type.value}_{metric.name}"
            if key not in metric_groups:
                metric_groups[key] = []
            metric_groups[key].append(metric.value)
        
        # Calculate statistics
        for key, values in metric_groups.items():
            if values:
                summary[key] = {
                    'count': len(values),
                    'average': statistics.mean(values),
                    'min': min(values),
                    'max': max(values),
                    'std_dev': statistics.stdev(values) if len(values) > 1 else 0
                }
        
        return summary
    
    def _calculate_anonova_summary(self) -> Dict[str, Any]:
        """Calculate ANONOVA behavior summary"""
        if not self.anonova_events:
            return {'total_events': 0}
        
        # Group by event type
        event_types = {}
        error_count = 0
        total_duration = 0
        duration_count = 0
        
        for event in self.anonova_events:
            # Count by type
            if event.event_type not in event_types:
                event_types[event.event_type] = {'count': 0, 'errors': 0}
            event_types[event.event_type]['count'] += 1
            
            # Count errors
            if not event.success:
                error_count += 1
                event_types[event.event_type]['errors'] += 1
            
            # Track duration
            if event.duration_ms:
                total_duration += event.duration_ms
                duration_count += 1
        
        return {
            'total_events': len(self.anonova_events),
            'error_count': error_count,
            'error_rate': error_count / len(self.anonova_events) if self.anonova_events else 0,
            'average_duration_ms': total_duration / duration_count if duration_count > 0 else 0,
            'event_types': event_types
        }
    
    def _save_snapshot(self):
        """Save current state snapshot"""
        try:
            # Save recent health checks
            health_data = [check.to_dict() for check in list(self.health_checks)[-1000:]]
            with open(self.health_file, 'w') as f:
                json.dump(health_data, f, indent=2)
            
            # Save recent metrics
            metrics_data = [metric.to_dict() for metric in list(self.metrics)[-5000:]]
            with open(self.metrics_file, 'w') as f:
                json.dump(metrics_data, f, indent=2)
            
            # Save ANONOVA events
            anonova_data = [event.to_dict() for event in list(self.anonova_events)[-2000:]]
            with open(self.anonova_file, 'w') as f:
                json.dump(anonova_data, f, indent=2)
                
        except Exception as e:
            logger.error(f"Failed to save snapshot: {e}")
    
    def generate_diagnostic_report(self) -> Dict[str, Any]:
        """Generate comprehensive diagnostic report"""
        summary = self.get_system_summary()
        
        # Add trending data
        summary['trends'] = {
            'cpu_trend': self._calculate_trend('cpu_usage'),
            'memory_trend': self._calculate_trend('memory_usage'),
            'error_trend': self._calculate_trend('error_rate')
        }
        
        # Add recommendations
        summary['recommendations'] = self._generate_recommendations()
        
        return summary
    
    def _calculate_trend(self, metric_name: str) -> Dict[str, Any]:
        """Calculate trend for a metric"""
        recent_values = []
        
        for metric in reversed(self.metrics):
            if metric.name == metric_name:
                recent_values.append(metric.value)
                if len(recent_values) >= 100:
                    break
        
        if len(recent_values) < 2:
            return {'trend': 'insufficient_data'}
        
        # Simple trend calculation
        recent_avg = statistics.mean(recent_values[:10])
        older_avg = statistics.mean(recent_values[-10:])
        
        if recent_avg > older_avg * 1.1:
            trend = 'increasing'
        elif recent_avg < older_avg * 0.9:
            trend = 'decreasing'
        else:
            trend = 'stable'
        
        return {
            'trend': trend,
            'recent_average': recent_avg,
            'change_percent': ((recent_avg - older_avg) / older_avg * 100) if older_avg > 0 else 0
        }
    
    def _generate_recommendations(self) -> List[str]:
        """Generate system recommendations"""
        recommendations = []
        
        # Check recent metrics
        recent_cpu = [m.value for m in self.metrics if m.name == 'cpu_usage'][-10:]
        recent_memory = [m.value for m in self.metrics if m.name == 'memory_usage'][-10:]
        
        if recent_cpu and statistics.mean(recent_cpu) > 80:
            recommendations.append("High CPU usage detected. Consider scaling resources or optimizing processes.")
        
        if recent_memory and statistics.mean(recent_memory) > 85:
            recommendations.append("High memory usage detected. Consider increasing memory or investigating memory leaks.")
        
        # Check error rates
        error_events = [e for e in self.anonova_events if not e.success]
        if len(error_events) > len(self.anonova_events) * 0.1:
            recommendations.append("High error rate in ANONOVA events. Review error logs and user reports.")
        
        # Check alerts
        active_alerts = self.get_active_alerts()
        if len(active_alerts) > 5:
            recommendations.append(f"{len(active_alerts)} active alerts require attention.")
        
        return recommendations

# Singleton instance
_diagnostics_instance = None

def get_diagnostics_engine() -> DiagnosticsEngine:
    """Get the singleton DiagnosticsEngine instance"""
    global _diagnostics_instance
    if _diagnostics_instance is None:
        _diagnostics_instance = DiagnosticsEngine()
    return _diagnostics_instance

# Test functionality
async def main():
    """Test the diagnostics engine"""
    engine = get_diagnostics_engine()
    
    # Perform some health checks
    try:
        await engine.perform_health_check("system_cpu")
        await engine.perform_health_check("system_memory")
        await engine.perform_health_check("system_disk")
    except Exception as e:
        logger.warning(f"Health check warning: {e}")
    
    # Record some test metrics
    engine.record_metric("api_latency", MetricType.LATENCY, 250, "ms", "api")
    engine.record_metric("error_rate", MetricType.ERROR_RATE, 0.02, "rate", "api")
    
    # Track ANONOVA events
    engine.track_anonova_event("chat_interaction", "user123", 1500, True)
    engine.track_anonova_event("voice_command", "user456", 3000, False, "Timeout error")
    
    # Generate report
    try:
        report = engine.generate_diagnostic_report()
        print(json.dumps(report, indent=2))
    except Exception as e:
        logger.error(f"Could not generate full report: {e}")
        # Generate partial report
        print("Partial Report:")
        print(f"Total metrics collected: {len(engine.metrics)}")
        print(f"Total health checks: {len(engine.health_checks)}")
        print(f"Active alerts: {len(engine.get_active_alerts())}")
        print(f"ANONOVA events tracked: {len(engine.anonova_events)}")

if __name__ == "__main__":
    asyncio.run(main()) 