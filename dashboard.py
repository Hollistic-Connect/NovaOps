#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NovaOps Web Dashboard

This module provides a web dashboard for NovaOps to monitor system status, tasks, and activities.
It uses Flask and Dash to create an interactive web interface.
"""

import os
import logging
import json
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from pathlib import Path
import threading
import time

from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import dash
from dash import dcc, html
from dash.dependencies import Input, Output, State
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

from memory_manager import get_memory_manager
from task_manager import get_task_manager
from scheduler import get_scheduler
from api_config import get_api_config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("dashboard")

# Initialize Flask app
app = Flask(__name__)
app.secret_key = os.environ.get('FLASK_SECRET_KEY', 'novaops_default_secret_key')

# Initialize login manager
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# User class for login management
class User(UserMixin):
    def __init__(self, id, username, password_hash, role):
        self.id = id
        self.username = username
        self.password_hash = password_hash
        self.role = role
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

# Placeholder for user storage - in production, use a database
users = {
    "admin": User("admin", "admin", generate_password_hash("admin"), "admin"),
    "user": User("user", "user", generate_password_hash("user"), "user"),
}

@login_manager.user_loader
def load_user(user_id):
    return users.get(user_id)

# Initialize Managers
memory_manager = get_memory_manager()
task_manager = get_task_manager()
scheduler = get_scheduler()

# Flask routes
@app.route('/')
@login_required
def index():
    """Render the main dashboard page."""
    return render_template('index.html', title='NovaOps Dashboard')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Handle user login."""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = users.get(username)
        
        if user and user.check_password(password):
            login_user(user)
            flash('Login successful', 'success')
            return redirect(url_for('index'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('login.html', title='Login')

@app.route('/logout')
@login_required
def logout():
    """Handle user logout."""
    logout_user()
    flash('You have been logged out', 'info')
    return redirect(url_for('login'))

@app.route('/api/tasks')
@login_required
def api_tasks():
    """API endpoint to get tasks."""
    tasks = task_manager.find_tasks(limit=100)
    return jsonify(tasks)

@app.route('/api/tasks/<task_id>')
@login_required
def api_task(task_id):
    """API endpoint to get a specific task."""
    task = task_manager.get_task(task_id)
    if task:
        return jsonify(task)
    return jsonify({"error": "Task not found"}), 404

@app.route('/api/tasks/create', methods=['POST'])
@login_required
def api_create_task():
    """API endpoint to create a task."""
    data = request.json
    if not data or not data.get('title') or not data.get('description') or not data.get('assignee'):
        return jsonify({"error": "Missing required fields"}), 400
    
    task = task_manager.create_task(
        title=data.get('title'),
        description=data.get('description'),
        assignee=data.get('assignee'),
        due_date=data.get('due_date'),
        priority=data.get('priority', 'medium'),
        tags=data.get('tags')
    )
    
    if task:
        return jsonify(task)
    return jsonify({"error": "Failed to create task"}), 500

@app.route('/api/tasks/update/<task_id>', methods=['POST'])
@login_required
def api_update_task(task_id):
    """API endpoint to update a task."""
    data = request.json
    if not data:
        return jsonify({"error": "Missing update data"}), 400
    
    task = task_manager.update_task(task_id, **data)
    
    if task:
        return jsonify(task)
    return jsonify({"error": "Failed to update task"}), 500

@app.route('/api/tasks/delete/<task_id>', methods=['POST'])
@login_required
def api_delete_task(task_id):
    """API endpoint to delete a task."""
    result = task_manager.delete_task(task_id)
    
    if result:
        return jsonify({"success": True})
    return jsonify({"error": "Failed to delete task"}), 500

@app.route('/api/jobs')
@login_required
def api_jobs():
    """API endpoint to get scheduled jobs."""
    jobs = scheduler.list_jobs()
    return jsonify(jobs)

@app.route('/api/memory/collections')
@login_required
def api_memory_collections():
    """API endpoint to get memory collections."""
    collections = memory_manager.list_collections()
    return jsonify(collections)

@app.route('/api/status')
@login_required
def api_status():
    """API endpoint to get system status."""
    # Get memory stats
    memory_stats = {
        "collections": len(memory_manager.list_collections()),
        "tasks": 0,
        "conversations": 0,
        "documents": 0
    }
    
    for collection in memory_manager.list_collections():
        if collection["name"] == "tasks":
            memory_stats["tasks"] = collection["count"]
        elif collection["name"] == "conversations":
            memory_stats["conversations"] = collection["count"]
        elif collection["name"] == "documents":
            memory_stats["documents"] = collection["count"]
    
    # Get task stats
    task_stats = {
        "pending": len(task_manager.get_pending_tasks()),
        "overdue": len(task_manager.get_overdue_tasks()),
        "due_soon": len(task_manager.get_due_soon_tasks(days=3))
    }
    
    # Get job stats
    job_stats = {
        "total": len(scheduler.list_jobs()),
        "enabled": len([job for job in scheduler.list_jobs() if job.get("enabled", False)]),
        "daily": len([job for job in scheduler.list_jobs() if job.get("type") == "daily"]),
        "weekly": len([job for job in scheduler.list_jobs() if job.get("type") == "weekly"]),
        "interval": len([job for job in scheduler.list_jobs() if job.get("type") == "interval"])
    }
    
    status = {
        "timestamp": datetime.now().isoformat(),
        "memory": memory_stats,
        "tasks": task_stats,
        "jobs": job_stats,
        "system": {
            "uptime": "Unknown",  # TODO: Track uptime
            "status": "operational"
        }
    }
    
    return jsonify(status)

@app.route('/api/run_job/<job_id>', methods=['POST'])
@login_required
def api_run_job(job_id):
    """API endpoint to run a scheduled job immediately."""
    job = scheduler.get_job(job_id)
    
    if not job:
        return jsonify({"error": "Job not found"}), 404
    
    # For now, we'll just return the job info since we can't
    # easily run it directly from the API
    return jsonify({
        "status": "acknowledged",
        "message": "Job execution requested",
        "job": job
    })

# Initialize Dash app
dash_app = dash.Dash(__name__, server=app, url_base_pathname='/dash/')

# Create Dash layout
dash_app.layout = html.Div([
    html.H1('NovaOps Analytics Dashboard'),
    
    html.Div([
        html.Div([
            html.H3('System Status'),
            dcc.Graph(id='status-graph'),
            dcc.Interval(
                id='status-interval',
                interval=5*1000,  # update every 5 seconds
                n_intervals=0
            )
        ], className='status-container'),
        
        html.Div([
            html.H3('Task Distribution'),
            dcc.Graph(id='task-status-graph'),
            dcc.Interval(
                id='task-interval',
                interval=10*1000,  # update every 10 seconds
                n_intervals=0
            )
        ], className='task-container')
    ], className='row'),
    
    html.Div([
        html.H3('Recent Tasks'),
        html.Div(id='recent-tasks-table'),
        dcc.Interval(
            id='tasks-interval',
            interval=15*1000,  # update every 15 seconds
            n_intervals=0
        )
    ], className='recent-tasks-container'),
    
    html.Div([
        html.H3('Scheduled Jobs'),
        html.Div(id='jobs-table'),
        dcc.Interval(
            id='jobs-interval',
            interval=30*1000,  # update every 30 seconds
            n_intervals=0
        )
    ], className='jobs-container'),
    
], className='dashboard-container')

# Dash callbacks
@dash_app.callback(
    Output('status-graph', 'figure'),
    Input('status-interval', 'n_intervals')
)
def update_status_graph(n):
    """Update the system status graph."""
    # Get current status
    status = json.loads(api_status().data)
    
    # Create status indicators
    memory_value = status['memory']['collections']
    task_value = status['tasks']['pending'] + status['tasks']['overdue'] + status['tasks']['due_soon']
    jobs_value = status['jobs']['enabled']
    
    fig = go.Figure()
    
    # Add gauge charts
    fig.add_trace(go.Indicator(
        mode="gauge+number",
        value=memory_value,
        title={'text': "Memory Collections"},
        domain={'row': 0, 'column': 0},
        gauge={'axis': {'range': [0, 10]}}
    ))
    
    fig.add_trace(go.Indicator(
        mode="gauge+number",
        value=task_value,
        title={'text': "Active Tasks"},
        domain={'row': 0, 'column': 1},
        gauge={'axis': {'range': [0, 50]}}
    ))
    
    fig.add_trace(go.Indicator(
        mode="gauge+number",
        value=jobs_value,
        title={'text': "Enabled Jobs"},
        domain={'row': 0, 'column': 2},
        gauge={'axis': {'range': [0, 20]}}
    ))
    
    # Update layout
    fig.update_layout(
        grid={'rows': 1, 'columns': 3},
        height=250,
        margin=dict(l=50, r=50, t=30, b=30)
    )
    
    return fig

@dash_app.callback(
    Output('task-status-graph', 'figure'),
    Input('task-interval', 'n_intervals')
)
def update_task_graph(n):
    """Update the task distribution graph."""
    # Get task data
    tasks = json.loads(api_tasks().data)
    
    # Count tasks by status
    status_counts = {}
    for task in tasks:
        status = task.get('status', 'pending')
        status_counts[status] = status_counts.get(status, 0) + 1
    
    # Create dataframe
    df = pd.DataFrame([
        {'Status': status, 'Count': count}
        for status, count in status_counts.items()
    ])
    
    # Create pie chart
    fig = px.pie(
        df, 
        values='Count', 
        names='Status', 
        title='Task Status Distribution',
        color_discrete_map={
            'pending': '#3498db',
            'in_progress': '#f39c12',
            'blocked': '#e74c3c',
            'completed': '#2ecc71',
            'cancelled': '#95a5a6',
            'review': '#9b59b6'
        }
    )
    
    # Update layout
    fig.update_layout(
        height=300,
        margin=dict(l=50, r=50, t=30, b=30)
    )
    
    return fig

@dash_app.callback(
    Output('recent-tasks-table', 'children'),
    Input('tasks-interval', 'n_intervals')
)
def update_tasks_table(n):
    """Update the recent tasks table."""
    # Get task data
    tasks = json.loads(api_tasks().data)
    
    # Sort by last_updated (newest first)
    tasks.sort(key=lambda x: x.get('last_updated', ''), reverse=True)
    
    # Create table
    if not tasks:
        return html.Div("No tasks found")
    
    headers = ['Title', 'Assignee', 'Status', 'Priority', 'Due Date']
    
    table_header = html.Thead(html.Tr([html.Th(h) for h in headers]))
    
    rows = []
    for task in tasks[:10]:  # Show only the 10 most recent tasks
        rows.append(html.Tr([
            html.Td(task.get('title', 'Untitled')),
            html.Td(task.get('assignee', 'Unassigned')),
            html.Td(task.get('status', 'pending')),
            html.Td(task.get('priority', 'medium')),
            html.Td(task.get('due_date', 'No due date'))
        ]))
    
    table_body = html.Tbody(rows)
    
    return html.Table([table_header, table_body], className='tasks-table')

@dash_app.callback(
    Output('jobs-table', 'children'),
    Input('jobs-interval', 'n_intervals')
)
def update_jobs_table(n):
    """Update the scheduled jobs table."""
    # Get job data
    jobs = json.loads(api_jobs().data)
    
    # Create table
    if not jobs:
        return html.Div("No jobs found")
    
    headers = ['Name', 'Type', 'Schedule', 'Enabled', 'Last Run']
    
    table_header = html.Thead(html.Tr([html.Th(h) for h in headers]))
    
    rows = []
    for job in jobs:
        # Format schedule text based on job type
        if job.get('type') == 'daily':
            schedule = f"Daily at {job.get('time', 'Unknown')}"
        elif job.get('type') == 'weekly':
            schedule = f"{job.get('day', 'Unknown')} at {job.get('time', 'Unknown')}"
        elif job.get('type') == 'interval':
            schedule = f"Every {job.get('interval', 'Unknown')} minutes"
        else:
            schedule = "Unknown"
            
        rows.append(html.Tr([
            html.Td(job.get('name', 'Untitled')),
            html.Td(job.get('type', 'Unknown')),
            html.Td(schedule),
            html.Td('Enabled' if job.get('enabled', False) else 'Disabled'),
            html.Td(job.get('last_run', 'Never'))
        ]))
    
    table_body = html.Tbody(rows)
    
    return html.Table([table_header, table_body], className='jobs-table')

# Create a basic HTML template for login - in a real app, you'd use a proper template file
with open('templates/login.html', 'w') as f:
    f.write('''
<!DOCTYPE html>
<html>
<head>
    <title>{{ title }}</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 0; padding: 0; background: #f5f5f5; }
        .login-container { max-width: 400px; margin: 100px auto; padding: 20px; background: white; border-radius: 5px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        h1 { text-align: center; color: #2c3e50; }
        .form-group { margin-bottom: 15px; }
        label { display: block; margin-bottom: 5px; }
        input[type="text"], input[type="password"] { width: 100%; padding: 8px; border: 1px solid #ddd; border-radius: 3px; }
        button { background: #3498db; color: white; border: none; padding: 10px 15px; border-radius: 3px; cursor: pointer; width: 100%; }
        button:hover { background: #2980b9; }
        .flash { padding: 10px; margin-bottom: 10px; border-radius: 3px; }
        .flash.error { background: #f8d7da; color: #721c24; }
        .flash.success { background: #d4edda; color: #155724; }
        .flash.info { background: #d1ecf1; color: #0c5460; }
    </style>
</head>
<body>
    <div class="login-container">
        <h1>NovaOps</h1>
        {% with messages = get_flashed_messages(with_categories=true) %}
            {% if messages %}
                {% for category, message in messages %}
                    <div class="flash {{ category }}">{{ message }}</div>
                {% endfor %}
            {% endif %}
        {% endwith %}
        <form method="post">
            <div class="form-group">
                <label for="username">Username:</label>
                <input type="text" id="username" name="username" required>
            </div>
            <div class="form-group">
                <label for="password">Password:</label>
                <input type="password" id="password" name="password" required>
            </div>
            <button type="submit">Login</button>
        </form>
    </div>
</body>
</html>
    ''')

# Create a basic HTML template for the index page - in a real app, you'd use a proper template file
with open('templates/index.html', 'w') as f:
    f.write('''
<!DOCTYPE html>
<html>
<head>
    <title>{{ title }}</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 0; padding: 0; background: #f5f5f5; }
        .container { max-width: 1200px; margin: 0 auto; padding: 20px; }
        .header { background: #2c3e50; color: white; padding: 20px; display: flex; justify-content: space-between; align-items: center; }
        .header h1 { margin: 0; }
        .nav a { color: white; text-decoration: none; margin-left: 20px; }
        .nav a:hover { text-decoration: underline; }
        .content { padding: 20px; }
        .dashboard-embed { width: 100%; height: 800px; border: none; }
    </style>
</head>
<body>
    <div class="header">
        <h1>NovaOps Dashboard</h1>
        <div class="nav">
            <a href="/dash/">Analytics</a>
            <a href="/logout">Logout</a>
        </div>
    </div>
    <div class="container">
        <div class="content">
            <iframe src="/dash/" class="dashboard-embed"></iframe>
        </div>
    </div>
</body>
</html>
    ''')

# Create the templates directory if it doesn't exist
Path('templates').mkdir(exist_ok=True)

def run_dashboard(host='0.0.0.0', port=5000):
    """Run the dashboard server."""
    app.run(host=host, port=port, debug=False)

def start_dashboard():
    """Start the dashboard in a separate thread."""
    dashboard_thread = threading.Thread(target=run_dashboard)
    dashboard_thread.daemon = True
    dashboard_thread.start()
    logger.info(f"Dashboard started on http://localhost:5000")
    return dashboard_thread

if __name__ == "__main__":
    # Load environment variables if running as a script
    try:
        exec(open("complete_env_setup.py").read())
    except Exception as e:
        print(f"Failed to load environment variables: {str(e)}")
    
    # Set logging to more verbose level
    logger.setLevel(logging.DEBUG)
    
    print("=" * 80)
    print("NovaOps Dashboard")
    print("=" * 80)
    
    # Additional configuration from environment
    host = os.environ.get('DASHBOARD_HOST', '127.0.0.1')
    port = int(os.environ.get('DASHBOARD_PORT', '5000'))
    
    print(f"Starting dashboard on http://{host}:{port}")
    print("Default login credentials:")
    print("  Username: admin")
    print("  Password: admin")
    
    # Start the scheduler
    scheduler.start()
    
    # Run the dashboard
    app.run(host=host, port=port, debug=True)  