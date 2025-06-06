"""
Tests for NovaOps Diagnostics Engine
"""

import pytest
import asyncio
from datetime import datetime, timedelta
import psutil

from core.diagnostics_engine import (
    DiagnosticsEngine,
    HealthStatus,
    MetricType,
    ComponentType
)

@pytest.fixture
async def diagnostics():
    """Create a diagnostics engine instance for testing"""
    engine = DiagnosticsEngine()
    yield engine
    # Cleanup
    await engine._save_snapshot()

@pytest.mark.asyncio
async def test_health_check(diagnostics):
    """Test basic health check functionality"""
    engine = await diagnostics
    # Register test component
    engine.components["test_component"] = {
        "type": ComponentType.SERVICE,
        "description": "Test component"
    }
    
    # Perform health check
    health = await engine.perform_health_check("test_component")
    
    # Verify health check result
    assert health.component == "test_component"
    assert health.status in [HealthStatus.HEALTHY, HealthStatus.WARNING, 
                           HealthStatus.CRITICAL, HealthStatus.UNKNOWN]
    assert isinstance(health.response_time_ms, (int, float))

@pytest.mark.asyncio
async def test_metric_recording(diagnostics):
    """Test metric recording and retrieval"""
    engine = await diagnostics
    # Record test metrics
    test_metrics = [
        ("cpu_usage", MetricType.CPU_USAGE, 50.0, "%"),
        ("memory_usage", MetricType.MEMORY_USAGE, 75.0, "%"),
        ("error_rate", MetricType.ERROR_RATE, 0.01, "errors/sec")
    ]
    
    for name, type_, value, unit in test_metrics:
        engine.record_metric(
            name=name,
            type=type_,
            value=value,
            unit=unit,
            component="system"
        )
    
    # Verify metrics were recorded
    assert len(engine.metrics) == len(test_metrics)
    
    # Check metric thresholds
    for name, type_, value, _ in test_metrics:
        if type_ == MetricType.ERROR_RATE and value > engine.thresholds['error_rate_warning']:
            assert any(alert['type'] == 'error_rate' for alert in engine.alerts)

@pytest.mark.asyncio
async def test_alert_system(diagnostics):
    """Test alert creation and management"""
    engine = await diagnostics
    # Create test alert
    engine._create_alert(
        component="test_component",
        status=HealthStatus.WARNING,
        message="Test alert",
        alert_type="test",
        data={"key": "value"}
    )
    
    # Verify alert was created
    assert len(engine.alerts) == 1
    alert = engine.alerts[0]
    assert alert['component'] == "test_component"
    assert alert['status'] == HealthStatus.WARNING.value
    assert alert['message'] == "Test alert"
    assert alert['type'] == "test"
    assert alert['data'] == {"key": "value"}
    
    # Test alert acknowledgment
    alert_id = alert['id']
    success = engine.acknowledge_alert(alert_id)
    assert success
    assert engine.alerts[0]['acknowledged']

@pytest.mark.asyncio
async def test_component_health_tracking(diagnostics):
    """Test component health history tracking"""
    engine = await diagnostics
    component = "test_component"
    
    # Simulate multiple health checks
    for _ in range(3):
        health = await engine.perform_health_check(component)
        await engine._track_component_health(component, health)
        await asyncio.sleep(0.1)
    
    # Verify health history
    assert component in engine.component_health_history
    assert len(engine.component_health_history[component]) > 0
    
    # Verify latency tracking
    assert component in engine.component_latency_history
    assert len(engine.component_latency_history[component]) > 0

@pytest.mark.asyncio
async def test_memory_tracking(diagnostics):
    """Test memory usage tracking and leak detection"""
    engine = await diagnostics
    # Record initial memory snapshot
    await engine._track_memory_usage()
    
    # Simulate memory growth
    initial_memory = psutil.virtual_memory().percent
    # This is just for testing - in reality, we'd see actual memory growth
    engine.memory_snapshots[-1]['used_percent'] = initial_memory + 15
    
    # Record new snapshot and check for leaks
    await engine._track_memory_usage()
    
    # Should have triggered a memory leak alert
    memory_leak_alerts = [
        alert for alert in engine.alerts
        if alert['type'] == "memory_leak"
    ]
    assert len(memory_leak_alerts) > 0

@pytest.mark.asyncio
async def test_connection_tracking(diagnostics):
    """Test connection failure tracking"""
    engine = await diagnostics
    component = "test_component"
    
    # Record multiple failures
    for _ in range(engine.thresholds['connection_failure_threshold'] + 1):
        engine.record_connection_failure(component)
    
    # Should have triggered an alert
    connection_alerts = [
        alert for alert in engine.alerts
        if alert['type'] == "connection_failure"
        and alert['component'] == component
    ]
    assert len(connection_alerts) > 0

@pytest.mark.asyncio
async def test_system_metrics(diagnostics):
    """Test system-wide metrics collection"""
    engine = await diagnostics
    # Collect system metrics
    engine._collect_system_metrics()
    
    # Verify basic system metrics were collected
    metric_types = {metric.type for metric in engine.metrics}
    assert MetricType.CPU_USAGE in metric_types
    assert MetricType.MEMORY_USAGE in metric_types
    assert MetricType.DISK_USAGE in metric_types

@pytest.mark.asyncio
async def test_alert_handlers(diagnostics):
    """Test custom alert handlers"""
    engine = await diagnostics
    # Create a test handler
    test_alerts = []
    def test_handler(alert):
        test_alerts.append(alert)
    
    # Register handler
    engine.register_alert_handler("test_type", test_handler)
    
    # Create an alert
    engine._create_alert(
        component="test_component",
        status=HealthStatus.WARNING,
        message="Test alert",
        alert_type="test_type"
    )
    
    # Verify handler was called
    assert len(test_alerts) == 1
    assert test_alerts[0]['type'] == "test_type"

@pytest.mark.asyncio
async def test_monitoring_loop(diagnostics):
    """Test the monitoring loop"""
    engine = await diagnostics
    # Start monitoring
    monitor_task = asyncio.create_task(
        engine.start_monitoring(interval_seconds=1)
    )
    
    # Let it run for a bit
    await asyncio.sleep(2)
    
    # Cancel the task
    monitor_task.cancel()
    try:
        await monitor_task
    except asyncio.CancelledError:
        pass
    
    # Verify metrics and health checks were collected
    assert len(engine.metrics) > 0
    assert len(engine.health_checks) > 0

@pytest.mark.asyncio
async def test_error_handling(diagnostics):
    """Test error handling in diagnostics operations"""
    engine = await diagnostics
    # Test invalid component health check
    health = await engine.perform_health_check("nonexistent_component")
    assert health.status == HealthStatus.UNKNOWN
    
    # Test invalid alert acknowledgment
    success = engine.acknowledge_alert("nonexistent_alert")
    assert not success
    
    # Test invalid metric type
    with pytest.raises(ValueError):
        engine.record_metric(
            name="test",
            type="invalid_type",
            value=1.0
        ) 