#!/usr/bin/env python3
"""
NovaOps Executive Dashboard - Multi-Page Interactive Control Center
"""

import os
import sys
import json
import asyncio
from datetime import datetime, timedelta
from pathlib import Path
from flask import Flask, render_template, jsonify, request, redirect, url_for
from flask_cors import CORS
import threading
import time
import logging
from typing import Dict, Any, List, Optional

# Add parent directory to path
sys.path.append(str(Path(__file__).parent))

# Import NovaOps modules
from core.brain_integration import get_brain
from core.executive_dashboard import get_executive_dashboard, DashboardView
from core.task_manager import get_task_manager, TaskStatus, TaskPriority
from agents.campaign_tracker import get_campaign_tracker
from core.finance_controller import get_finance_controller
from memory.logger import get_activity_log
from core.hallucination_manager import (
    get_hallucination_manager,
    HallucinationType,
    ConfidenceLevel,
    DetectionMethod
)
from core.llm import get_llm_interface
from core.memory import get_memory_manager

# Initialize Flask app
app = Flask(__name__, 
    static_folder='ui/static',
    template_folder='ui/templates'
)
CORS(app)

# Global references
brain = None
dashboard = None
task_manager = None
campaign_tracker = None
finance_controller = None
hallucination_manager = None  # Add hallucination manager

def init_novaops():
    """Initialize NovaOps modules"""
    global brain, dashboard, task_manager, campaign_tracker, finance_controller, hallucination_manager
    
    print("🔧 Initializing NovaOps modules...")
    brain = get_brain()
    dashboard = get_executive_dashboard()
    task_manager = get_task_manager()
    
    try:
        campaign_tracker = get_campaign_tracker()
    except:
        campaign_tracker = None
        
    try:
        finance_controller = get_finance_controller()
    except:
        finance_controller = None
    
    # Initialize hallucination manager
    try:
        hallucination_manager = get_hallucination_manager()
        print("✅ Hallucination manager initialized")
    except Exception as e:
        hallucination_manager = None
        print(f"❌ Failed to initialize hallucination manager: {e}")
    
    print("✅ NovaOps modules initialized")

# Routes for different pages
@app.route('/')
def index():
    """Main dashboard overview"""
    return render_template('dashboard.html')

@app.route('/tasks')
def tasks_page():
    """Task management page"""
    return render_template('tasks.html')

@app.route('/calendar')
def calendar_page():
    """Calendar and scheduling page"""
    return render_template('calendar.html')

@app.route('/campaigns')
def campaigns_page():
    """Campaign management page"""
    return render_template('campaigns.html')

@app.route('/analytics')
def analytics_page():
    """Analytics and metrics page"""
    return render_template('analytics.html')

@app.route('/brain')
def brain_page():
    """Brain integration and AI status page"""
    return render_template('brain.html')

@app.route('/finance')
def finance_page():
    """Financial dashboard page"""
    return render_template('finance.html')

@app.route('/communications')
def communications_page():
    """Communications and messaging page"""
    return render_template('communications.html')

@app.route('/settings')
def settings_page():
    """System settings and configuration"""
    return render_template('settings.html')

@app.route('/hallucinations')
def hallucinations_page():
    """Hallucination detection and monitoring dashboard"""
    return render_template('hallucinations.html')

# API endpoints
@app.route('/api/status')
def api_status():
    """Get system status"""
    try:
        health = brain.get_brain_health()
        status = dashboard.get_dashboard_view(DashboardView.OVERVIEW)
        
        return jsonify({
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'brain_health': health,
            'system_status': status,
            'modules': {
                'total': health['total_modules'],
                'active': health['active_modules'],
                'percentage': health['availability_percentage']
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/tasks')
def api_tasks():
    """Get all tasks"""
    try:
        tasks = task_manager.get_all_tasks()
        stats = task_manager.get_task_stats()
        
        return jsonify({
            'success': True,
            'tasks': [t.to_dict() for t in tasks],
            'stats': stats
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/tasks', methods=['POST'])
def api_create_task():
    """Create a new task"""
    try:
        data = request.json
        task = task_manager.create_task(
            title=data['title'],
            description=data.get('description', ''),
            priority=TaskPriority(data.get('priority', 'medium')),
            assigned_to=data.get('assigned_to'),
            due_date=data.get('due_date')
        )
        return jsonify({'success': True, 'task': task.to_dict()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/tasks/<task_id>', methods=['PUT'])
def api_update_task(task_id):
    """Update a task"""
    try:
        data = request.json
        task = task_manager.update_task(task_id, **data)
        return jsonify({'success': True, 'task': task.to_dict()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/tasks/<task_id>/complete', methods=['POST'])
def api_complete_task(task_id):
    """Complete a task"""
    try:
        task = task_manager.complete_task(task_id)
        return jsonify({'success': True, 'task': task.to_dict()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/campaigns')
def api_campaigns():
    """Get all campaigns"""
    try:
        if not campaign_tracker:
            return jsonify({'success': True, 'campaigns': []})
            
        campaigns = campaign_tracker.get_all_campaigns()
        return jsonify({
            'success': True,
            'campaigns': [c.to_dict() for c in campaigns]
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/campaigns/metrics')
def api_campaign_metrics():
    """Get campaign metrics for visualization"""
    # ... existing code ...

# Hallucination API endpoints
@app.route('/api/hallucinations')
def api_hallucinations():
    """Get hallucination records with optional filtering"""
    try:
        if not hallucination_manager:
            return jsonify({'success': False, 'error': 'Hallucination manager not initialized'}), 500
            
        # Get query parameters
        limit = request.args.get('limit', 100, type=int)
        hallucination_type = request.args.get('type')
        confidence = request.args.get('confidence')
        reviewed = request.args.get('reviewed')
        
        # Convert string parameters to proper types
        if hallucination_type:
            hallucination_type = HallucinationType(hallucination_type)
            
        if confidence:
            confidence = ConfidenceLevel(confidence)
        
        if reviewed is not None:
            reviewed = reviewed.lower() == 'true'
            
        # Get records from detector
        records = hallucination_manager.detector.get_records(
            limit=limit,
            hallucination_type=hallucination_type,
            confidence_min=confidence,
            reviewed=reviewed
        )
        
        # Convert records to JSON-serializable format
        records_json = [record.to_dict() for record in records]
        
        return jsonify({
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'records': records_json,
            'count': len(records_json)
        })
        
    except Exception as e:
        import traceback
        return jsonify({
            'success': False, 
            'error': str(e),
            'trace': traceback.format_exc()
        }), 500

@app.route('/api/hallucinations/stats')
def api_hallucination_stats():
    """Get statistics about hallucination records"""
    try:
        if not hallucination_manager:
            return jsonify({'success': False, 'error': 'Hallucination manager not initialized'}), 500
            
        stats = hallucination_manager.detector.get_stats()
        
        return jsonify({
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'stats': stats
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/hallucinations/<record_id>/review', methods=['POST'])
def api_mark_hallucination_reviewed(record_id):
    """Mark a hallucination record as reviewed"""
    try:
        if not hallucination_manager:
            return jsonify({'success': False, 'error': 'Hallucination manager not initialized'}), 500
            
        data = request.get_json()
        notes = data.get('notes', '')
        
        success = hallucination_manager.detector.mark_reviewed(record_id, notes)
        
        if success:
            return jsonify({
                'success': True,
                'message': f'Record {record_id} marked as reviewed'
            })
        else:
            return jsonify({
                'success': False,
                'error': f'Record {record_id} not found'
            }), 404
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/hallucinations/test', methods=['POST'])
def api_test_hallucination_detection():
    """Test hallucination detection on provided content"""
    try:
        if not hallucination_manager:
            return jsonify({'success': False, 'error': 'Hallucination manager not initialized'}), 500
            
        data = request.get_json()
        content = data.get('content')
        context = data.get('context')
        
        if not content:
            return jsonify({'success': False, 'error': 'Content is required'}), 400
            
        # Create async task for detection
        async def run_detection():
            records = await hallucination_manager.detect_hallucinations(
                content=content,
                context=context
            )
            return [record.to_dict() for record in records]
            
        # Run detection asynchronously
        loop = asyncio.new_event_loop()
        records_json = loop.run_until_complete(run_detection())
        loop.close()
        
        return jsonify({
            'success': True,
            'content': content,
            'detected': len(records_json) > 0,
            'records': records_json
        })
        
    except Exception as e:
        import traceback
        return jsonify({
            'success': False, 
            'error': str(e),
            'trace': traceback.format_exc()
        }), 500

@app.route('/api/analytics')
def api_analytics():
    """Get analytics data"""
    try:
        # Get various metrics
        task_stats = task_manager.get_task_stats()
        brain_stats = brain.get_brain_health()
        
        # Financial metrics if available
        financial_data = {}
        if finance_controller:
            financial_data = {
                'total_balance': finance_controller.get_total_balance(),
                'accounts': len(finance_controller.accounts)
            }
        
        # Activity metrics
        recent_activities = get_activity_log(hours=24)
        
        return jsonify({
            'success': True,
            'analytics': {
                'tasks': task_stats,
                'brain': brain_stats,
                'finance': financial_data,
                'activities': {
                    'last_24h': len(recent_activities),
                    'recent': recent_activities[:10]
                }
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/brain/modules')
def api_brain_modules():
    """Get brain module status"""
    try:
        modules = []
        for name, module in brain.modules.items():
            modules.append({
                'name': name,
                'status': 'active',
                'type': module.__class__.__name__
            })
        
        return jsonify({
            'success': True,
            'modules': modules
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/brain/execute', methods=['POST'])
def api_brain_execute():
    """Execute a brain command"""
    try:
        data = request.json
        command = data.get('command')
        params = data.get('params', {})
        
        # Execute command asynchronously
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(brain.execute_command(command, params))
        
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/calendar/events')
def api_calendar_events():
    """Get calendar events (tasks with due dates)"""
    try:
        tasks = task_manager.get_all_tasks()
        events = []
        
        for task in tasks:
            if task.due_date:
                events.append({
                    'id': task.id,
                    'title': task.title,
                    'start': task.due_date.isoformat(),
                    'color': '#ff6b6b' if task.priority == TaskPriority.HIGH else '#4ecdc4',
                    'url': f'/tasks?id={task.id}'
                })
        
        return jsonify({
            'success': True,
            'events': events
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# Hallucination API endpoints
@app.route('/api/hallucinations', methods=['GET'])
def api_get_hallucinations():
    """Get all hallucinations"""
    try:
        if not hallucination_manager:
            return jsonify({'success': True, 'hallucinations': []})
            
        hallucinations = hallucination_manager.get_all_hallucinations()
        return jsonify({
            'success': True,
            'hallucinations': [h.to_dict() for h in hallucinations]
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/hallucinations', methods=['POST'])
def api_create_hallucination():
    """Create a new hallucination record"""
    try:
        data = request.json
        hallucination = hallucination_manager.create_hallucination(
            type=HallucinationType(data['type']),
            description=data.get('description', ''),
            confidence=ConfidenceLevel(data.get('confidence', 'medium')),
            method=DetectionMethod(data.get('method', 'automatic')),
            timestamp=datetime.now()
        )
        return jsonify({'success': True, 'hallucination': hallucination.to_dict()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/hallucinations/<hallucination_id>', methods=['PUT'])
def api_update_hallucination(hallucination_id):
    """Update a hallucination record"""
    try:
        data = request.json
        hallucination = hallucination_manager.update_hallucination(hallucination_id, **data)
        return jsonify({'success': True, 'hallucination': hallucination.to_dict()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/hallucinations/<hallucination_id>', methods=['DELETE'])
def api_delete_hallucination(hallucination_id):
    """Delete a hallucination record"""
    try:
        hallucination_manager.delete_hallucination(hallucination_id)
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

def create_dashboard_templates():
    """Create the dashboard template files"""
    templates_dir = Path("ui/templates")
    templates_dir.mkdir(parents=True, exist_ok=True)
    
    # Base template
    base_template = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}NovaOps Dashboard{% endblock %}</title>
    
    <!-- CSS -->
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css" rel="stylesheet">
    <link href="{{ url_for('static', filename='css/dashboard.css') }}" rel="stylesheet">
    
    <!-- Custom CSS for each page -->
    {% block styles %}{% endblock %}
</head>
<body>
    <!-- Sidebar -->
    <nav class="sidebar">
        <div class="sidebar-header">
            <h3>🧠 NovaOps</h3>
            <p class="text-muted small">MystiConnect AI</p>
        </div>
        
        <ul class="nav flex-column">
            <li class="nav-item">
                <a class="nav-link {% if request.endpoint == 'index' %}active{% endif %}" href="/">
                    <i class="fas fa-home"></i> Dashboard
                </a>
            </li>
            <li class="nav-item">
                <a class="nav-link {% if request.endpoint == 'tasks_page' %}active{% endif %}" href="/tasks">
                    <i class="fas fa-tasks"></i> Tasks
                </a>
            </li>
            <li class="nav-item">
                <a class="nav-link {% if request.endpoint == 'calendar_page' %}active{% endif %}" href="/calendar">
                    <i class="fas fa-calendar"></i> Calendar
                </a>
            </li>
            <li class="nav-item">
                <a class="nav-link {% if request.endpoint == 'campaigns_page' %}active{% endif %}" href="/campaigns">
                    <i class="fas fa-bullhorn"></i> Campaigns
                </a>
            </li>
            <li class="nav-item">
                <a class="nav-link {% if request.endpoint == 'analytics_page' %}active{% endif %}" href="/analytics">
                    <i class="fas fa-chart-line"></i> Analytics
                </a>
            </li>
            <li class="nav-item">
                <a class="nav-link {% if request.endpoint == 'brain_page' %}active{% endif %}" href="/brain">
                    <i class="fas fa-brain"></i> AI Brain
                </a>
            </li>
            <li class="nav-item">
                <a class="nav-link {% if request.endpoint == 'finance_page' %}active{% endif %}" href="/finance">
                    <i class="fas fa-dollar-sign"></i> Finance
                </a>
            </li>
            <li class="nav-item">
                <a class="nav-link {% if request.endpoint == 'communications_page' %}active{% endif %}" href="/communications">
                    <i class="fas fa-envelope"></i> Comms
                </a>
            </li>
            <li class="nav-item mt-auto">
                <a class="nav-link {% if request.endpoint == 'settings_page' %}active{% endif %}" href="/settings">
                    <i class="fas fa-cog"></i> Settings
                </a>
            </li>
        </ul>
        
        <div class="sidebar-footer">
            <div class="connection-status" id="connectionStatus">
                <i class="fas fa-circle text-success"></i> Connected
            </div>
        </div>
    </nav>
    
    <!-- Main Content -->
    <main class="main-content">
        <div class="container-fluid">
            {% block content %}{% endblock %}
        </div>
    </main>
    
    <!-- Scripts -->
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    <script src="https://code.jquery.com/jquery-3.6.0.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <script src="{{ url_for('static', filename='js/dashboard.js') }}"></script>
    
    <!-- Page specific scripts -->
    {% block scripts %}{% endblock %}
</body>
</html>'''
    
    # Dashboard template
    dashboard_template = '''{% extends "base.html" %}

{% block title %}NovaOps Executive Dashboard{% endblock %}

{% block content %}
<div class="row mb-4">
    <div class="col">
        <h1>Executive Dashboard</h1>
        <p class="text-muted">Real-time system overview and control center</p>
    </div>
    <div class="col-auto">
        <button class="btn btn-primary" onclick="refreshDashboard()">
            <i class="fas fa-sync"></i> Refresh
        </button>
    </div>
</div>

<!-- System Status Cards -->
<div class="row mb-4">
    <div class="col-md-3">
        <div class="card status-card">
            <div class="card-body">
                <h5 class="card-title">Brain Health</h5>
                <div class="display-4" id="brainHealth">--</div>
                <p class="text-muted">Module availability</p>
            </div>
        </div>
    </div>
    <div class="col-md-3">
        <div class="card status-card">
            <div class="card-body">
                <h5 class="card-title">Active Tasks</h5>
                <div class="display-4" id="activeTasks">--</div>
                <p class="text-muted">In progress</p>
            </div>
        </div>
    </div>
    <div class="col-md-3">
        <div class="card status-card">
            <div class="card-body">
                <h5 class="card-title">Campaigns</h5>
                <div class="display-4" id="activeCampaigns">--</div>
                <p class="text-muted">Running</p>
            </div>
        </div>
    </div>
    <div class="col-md-3">
        <div class="card status-card">
            <div class="card-body">
                <h5 class="card-title">System Load</h5>
                <div class="display-4" id="systemLoad">--</div>
                <p class="text-muted">CPU usage</p>
            </div>
        </div>
    </div>
</div>

<!-- Activity Timeline and Quick Actions -->
<div class="row">
    <div class="col-md-8">
        <div class="card">
            <div class="card-header">
                <h5 class="mb-0">Recent Activity</h5>
            </div>
            <div class="card-body">
                <div id="activityTimeline" class="activity-timeline">
                    <!-- Activity items will be loaded here -->
                </div>
            </div>
        </div>
    </div>
    <div class="col-md-4">
        <div class="card">
            <div class="card-header">
                <h5 class="mb-0">Quick Actions</h5>
            </div>
            <div class="card-body">
                <div class="d-grid gap-2">
                    <button class="btn btn-primary" onclick="createTask()">
                        <i class="fas fa-plus"></i> New Task
                    </button>
                    <button class="btn btn-success" onclick="generateReport()">
                        <i class="fas fa-file-alt"></i> Generate Report
                    </button>
                    <button class="btn btn-info" onclick="runDiagnostics()">
                        <i class="fas fa-stethoscope"></i> Run Diagnostics
                    </button>
                    <button class="btn btn-warning" onclick="syncData()">
                        <i class="fas fa-sync"></i> Sync All Data
                    </button>
                </div>
            </div>
        </div>
        
        <!-- Active Modules -->
        <div class="card mt-3">
            <div class="card-header">
                <h5 class="mb-0">Active Modules</h5>
            </div>
            <div class="card-body">
                <div id="modulesList" class="modules-list">
                    <!-- Modules will be loaded here -->
                </div>
            </div>
        </div>
    </div>
</div>
{% endblock %}

{% block scripts %}
<script>
// Dashboard specific JavaScript
let refreshInterval;

function initDashboard() {
    loadSystemStatus();
    loadActivityTimeline();
    loadModules();
    
    // Auto-refresh every 30 seconds
    refreshInterval = setInterval(refreshDashboard, 30000);
}

function refreshDashboard() {
    loadSystemStatus();
    loadActivityTimeline();
}

function loadSystemStatus() {
    $.get('/api/status', function(data) {
        if (data.success) {
            $('#brainHealth').text(data.brain_health.availability_percentage.toFixed(1) + '%');
            
            // Load task stats
            $.get('/api/tasks', function(taskData) {
                if (taskData.success) {
                    const activeTasks = taskData.tasks.filter(t => t.status === 'in_progress').length;
                    $('#activeTasks').text(activeTasks);
                }
            });
            
            // Update system load (mock for now)
            $('#systemLoad').text(Math.floor(Math.random() * 30 + 20) + '%');
        }
    });
}

function loadActivityTimeline() {
    $.get('/api/analytics', function(data) {
        if (data.success && data.analytics.activities) {
            const timeline = $('#activityTimeline');
            timeline.empty();
            
            data.analytics.activities.recent.forEach(activity => {
                const item = $('<div class="activity-item">').html(`
                    <div class="activity-icon">
                        <i class="fas fa-circle"></i>
                    </div>
                    <div class="activity-content">
                        <strong>${activity.type}</strong>
                        <p class="mb-0">${activity.description || 'Activity logged'}</p>
                        <small class="text-muted">${new Date(activity.timestamp).toLocaleString()}</small>
                    </div>
                `);
                timeline.append(item);
            });
        }
    });
}

function loadModules() {
    $.get('/api/brain/modules', function(data) {
        if (data.success) {
            const modulesList = $('#modulesList');
            modulesList.empty();
            
            data.modules.forEach(module => {
                const item = $('<div class="module-item">').html(`
                    <i class="fas fa-cube text-success"></i>
                    <span>${module.name}</span>
                `);
                modulesList.append(item);
            });
        }
    });
}

// Quick action functions
function createTask() {
    window.location.href = '/tasks?action=new';
}

function generateReport() {
    alert('Generating comprehensive report...');
    // Implement report generation
}

function runDiagnostics() {
    $.post('/api/brain/execute', {
        command: 'health.check',
        params: {}
    }, function(data) {
        alert('Diagnostics complete. Check the activity log for details.');
        refreshDashboard();
    });
}

function syncData() {
    alert('Syncing all data sources...');
    // Implement data sync
}

// Initialize on page load
$(document).ready(initDashboard);

// Cleanup on page unload
$(window).on('beforeunload', function() {
    if (refreshInterval) {
        clearInterval(refreshInterval);
    }
});
</script>
{% endblock %}'''
    
    # Save templates
    (templates_dir / "base.html").write_text(base_template)
    (templates_dir / "dashboard.html").write_text(dashboard_template)
    
    # Create other page templates (simplified versions)
    pages = ['tasks', 'calendar', 'campaigns', 'analytics', 'brain', 'finance', 'communications', 'settings']
    
    for page in pages:
        template = f'''
{{% extends "base.html" %}}

{{% block title %}}{page.capitalize()} - NovaOps{{% endblock %}}

{{% block content %}}
<div class="row mb-4">
    <div class="col">
        <h1>{page.capitalize()}</h1>
        <p class="text-muted">{page.capitalize()} management and control</p>
    </div>
</div>

<div class="card">
    <div class="card-body">
        <p>Full {page} interface coming soon...</p>
    </div>
</div>
{{% endblock %}}'''
        
        (templates_dir / f"{page}.html").write_text(template)
    
    # Create static directories
    static_dir = Path("ui/static")
    (static_dir / "css").mkdir(parents=True, exist_ok=True)
    (static_dir / "js").mkdir(parents=True, exist_ok=True)
    
    # Create CSS file
    css_content = '''
/* NovaOps Dashboard Styles */
:root {
    --sidebar-width: 250px;
    --primary-color: #6c5ce7;
    --secondary-color: #a29bfe;
    --success-color: #00b894;
    --warning-color: #fdcb6e;
    --danger-color: #ff6b6b;
    --dark-bg: #2d3436;
    --light-bg: #f5f6fa;
}

body {
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    background-color: var(--light-bg);
}

/* Sidebar */
.sidebar {
    position: fixed;
    top: 0;
    left: 0;
    height: 100vh;
    width: var(--sidebar-width);
    background-color: var(--dark-bg);
    color: white;
    overflow-y: auto;
    z-index: 1000;
}

.sidebar-header {
    padding: 20px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.sidebar-header h3 {
    margin: 0;
    font-size: 1.5rem;
}

.sidebar .nav-link {
    color: rgba(255, 255, 255, 0.7);
    padding: 12px 20px;
    display: flex;
    align-items: center;
    transition: all 0.3s;
}

.sidebar .nav-link:hover {
    color: white;
    background-color: rgba(255, 255, 255, 0.1);
}

.sidebar .nav-link.active {
    color: white;
    background-color: var(--primary-color);
}

.sidebar .nav-link i {
    width: 20px;
    margin-right: 10px;
}

.sidebar-footer {
    padding: 20px;
    border-top: 1px solid rgba(255, 255, 255, 0.1);
    margin-top: auto;
}

/* Main Content */
.main-content {
    margin-left: var(--sidebar-width);
    padding: 20px;
    min-height: 100vh;
}

/* Status Cards */
.status-card {
    border: none;
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
    transition: transform 0.3s;
}

.status-card:hover {
    transform: translateY(-5px);
}

.status-card .display-4 {
    font-size: 2.5rem;
    font-weight: bold;
    color: var(--primary-color);
}

/* Activity Timeline */
.activity-timeline {
    max-height: 400px;
    overflow-y: auto;
}

.activity-item {
    display: flex;
    padding: 15px 0;
    border-bottom: 1px solid #eee;
}

.activity-item:last-child {
    border-bottom: none;
}

.activity-icon {
    width: 40px;
    text-align: center;
    color: var(--primary-color);
}

.activity-content {
    flex: 1;
}

/* Modules List */
.modules-list {
    max-height: 300px;
    overflow-y: auto;
}

.module-item {
    padding: 8px 0;
    display: flex;
    align-items: center;
}

.module-item i {
    margin-right: 10px;
}

/* Connection Status */
.connection-status {
    display: flex;
    align-items: center;
    font-size: 0.9rem;
}

.connection-status i {
    margin-right: 5px;
    font-size: 0.6rem;
}

/* Responsive */
@media (max-width: 768px) {
    .sidebar {
        transform: translateX(-100%);
    }
    
    .main-content {
        margin-left: 0;
    }
}'''
    
    (static_dir / "css" / "dashboard.css").write_text(css_content)
    
    # Create JS file
    js_content = '''
// NovaOps Dashboard JavaScript

// Global functions
function showNotification(message, type = 'info') {
    console.log(`[${type.toUpperCase()}] ${message}`);
    // Add toast notification implementation here
}

// API helper
function apiCall(url, method = 'GET', data = null) {
    const options = {
        method: method,
        headers: {
            'Content-Type': 'application/json'
        }
    };
    
    if (data) {
        options.body = JSON.stringify(data);
    }
    
    return fetch(url, options).then(res => res.json());
}

// Connection status monitoring
let connectionCheckInterval;

function startConnectionMonitoring() {
    connectionCheckInterval = setInterval(checkConnection, 5000);
}

function checkConnection() {
    apiCall('/api/status')
        .then(data => {
            if (data.success) {
                updateConnectionStatus(true);
            }
        })
        .catch(() => {
            updateConnectionStatus(false);
        });
}

function updateConnectionStatus(connected) {
    const statusEl = document.getElementById('connectionStatus');
    if (connected) {
        statusEl.innerHTML = '<i class="fas fa-circle text-success"></i> Connected';
    } else {
        statusEl.innerHTML = '<i class="fas fa-circle text-danger"></i> Disconnected';
    }
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    startConnectionMonitoring();
    checkConnection();
});'''
    
    (static_dir / "js" / "dashboard.js").write_text(js_content)
    
    print("✅ Dashboard templates created successfully")

def start_dashboard_server():
    """Start the dashboard server"""
    try:
        # Initialize NovaOps
        init_novaops()
        
        # Create templates
        create_dashboard_templates()
        
        print("\n🌟 NovaOps Web Dashboard starting...")
        print("🌐 Open http://localhost:5000 in your browser")
        print("✨ Press Ctrl+C to stop\n")
        
        # Run Flask app
        app.run(host='0.0.0.0', port=5000, debug=False)
        
    except KeyboardInterrupt:
        print("\n👋 Dashboard stopped")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    start_dashboard_server()