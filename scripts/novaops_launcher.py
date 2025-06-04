#!/usr/bin/env python3
"""
NovaOps Launcher Script

This script initializes and starts the NovaOps system.
It loads all components, starts agents, and launches the service.
"""

import os
import sys
import time
import json
import logging
import argparse
from datetime import datetime
from pathlib import Path
import socket

# Add the current directory to Python path for proper imports
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, parent_dir)

# Configure root logger
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(os.path.join(parent_dir, f"novaops_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"))
    ]
)
logger = logging.getLogger('novaops.launcher')

# Banner text
BANNER = """
███╗   ██╗ ██████╗ ██╗   ██╗ █████╗  ██████╗ ██████╗ ███████╗
████╗  ██║██╔═══██╗██║   ██║██╔══██╗██╔═══██╗██╔══██╗██╔════╝
██╔██╗ ██║██║   ██║██║   ██║███████║██║   ██║██████╔╝███████╗
██║╚██╗██║██║   ██║╚██╗ ██╔╝██╔══██║██║   ██║██╔═══╝ ╚════██║
██║ ╚████║╚██████╔╝ ╚████╔╝ ██║  ██║╚██████╔╝██║     ███████║
╚═╝  ╚═══╝ ╚═════╝   ╚═══╝  ╚═╝  ╚═╝ ╚═════╝ ╚═╝     ╚══════╝
                                                             
MystiConnect Autonomous Operations System
"""

def speak_greeting(message):
    """Speak a greeting using TTS
    
    Args:
        message: Message to speak
    """
    try:
        import pyttsx3
        engine = pyttsx3.init()
        engine.say(message)
        engine.runAndWait()
        logger.info(f"Spoke greeting: {message}")
    except ImportError:
        logger.warning("pyttsx3 not installed. Install with: pip install pyttsx3")
        print(f"Welcome message: {message}")
    except Exception as e:
        logger.warning(f"Error speaking greeting: {str(e)}")
        print(f"Welcome message: {message}")

def import_components():
    """Import and initialize all NovaOps components
    
    Returns:
        Dictionary of component modules
    """
    components = {}
    
    # Import core components
    try:
        logger.info("Importing core components...")
        
        # First import Knowledge Manager and Memory
        from core import knowledge_manager
        from memory import logger as memory_logger
        
        components["knowledge"] = knowledge_manager
        components["memory"] = memory_logger
        
        # Then import Brain (which needs Knowledge)
        from core import brain
        components["brain"] = brain
        
        logger.info("Core components imported successfully")
    except ImportError as e:
        logger.error(f"Failed to import core components: {str(e)}")
        sys.exit(1)
    
    # Import agents
    try:
        logger.info("Importing agent modules...")
        from agents import ai_monitor, app_health, bug_tracker, task_master
        
        components["agents"] = {
            "ai_monitor": ai_monitor,
            "app_health": app_health,
            "bug_tracker": bug_tracker,
            "task_master": task_master
        }
        
        logger.info(f"Imported {len(components['agents'])} agent modules")
    except ImportError as e:
        logger.warning(f"Failed to import some agent modules: {str(e)}")
        components["agents"] = {}
    
    # Import Discord integration
    try:
        # Use relative import to avoid 'novaops' module issues
        from discord import client
        components["discord"] = client
        logger.info("Discord integration imported successfully")
    except ImportError as e:
        logger.warning(f"Discord integration not available: {str(e)}")
    
    # Import automations
    try:
        from automations import scheduler, daily_report, bug_sync
        components["automations"] = {
            "scheduler": scheduler,
            "daily_report": daily_report,
            "bug_sync": bug_sync
        }
        logger.info("Automations imported successfully")
    except ImportError as e:
        logger.warning(f"Automations not available: {str(e)}")
    
    return components

def check_knowledge_base():
    """Check if the knowledge base is properly loaded
    
    Returns:
        True if knowledge base is valid, False otherwise
    """
    # Use the global instance directly
    from core.knowledge_manager import _knowledge_manager
    
    # Get all categories
    categories = _knowledge_manager.get_all_categories()
    doc_count = sum(len(_knowledge_manager.get_category_documents(cat)) for cat in categories)
    
    logger.info(f"Knowledge base contains {doc_count} documents across {len(categories)} categories")
    return doc_count > 0

def create_initial_snapshot(components):
    """Create an initial system snapshot
    
    Args:
        components: Dictionary of component modules
    """
    # Get memory module
    memory = components.get("memory")
    if not memory:
        logger.warning("Memory module not available, skipping initial snapshot")
        return
    
    # Create snapshot with system info
    import platform
    
    snapshot_data = {
        "system_info": {
            "platform": platform.platform(),
            "python_version": platform.python_version(),
            "processors": os.cpu_count(),
            "hostname": platform.node()
        },
        "loaded_components": list(components.keys()),
        "agents": list(components.get("agents", {}).keys())
    }
    
    try:
        memory.create_system_snapshot(snapshot_data)
        logger.info("Created initial system snapshot")
    except Exception as e:
        logger.error(f"Failed to create system snapshot: {str(e)}")

def start_ui_server():
    """Start the UI server in a separate thread"""
    try:
        import threading
        import http.server
        import socketserver
        
        # Check if port is already in use
        def is_port_in_use(port):
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                return s.connect_ex(('localhost', port)) == 0
        
        PORT = 8080
        ui_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ui")
        
        if not os.path.exists(ui_dir):
            logger.error(f"UI directory not found at {ui_dir}")
            return False
            
        logger.info(f"Starting UI server from directory: {ui_dir}")
        
        # Find an available port
        port = PORT
        max_attempts = 3
        for attempt in range(max_attempts):
            if is_port_in_use(port):
                logger.warning(f"Port {port} is already in use, trying {port+1}...")
                port += 1
            else:
                break
        
        class NovaOpsUIHandler(http.server.SimpleHTTPRequestHandler):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, directory=str(ui_dir), **kwargs)
                
            def log_message(self, format, *args):
                # Redirect logs to our logger
                logger.debug(f"UI Server: {format % args}")
        
        # Allow socket reuse
        socketserver.TCPServer.allow_reuse_address = True
        
        # Try to create the server
        httpd = socketserver.TCPServer(("0.0.0.0", port), NovaOpsUIHandler)
        
        def run_server():
            logger.info(f"UI server running at http://localhost:{port}")
            
            # Print a message to make it easy to find the URL
            print("")
            print("="*60)
            print(f"NovaOps UI available at: http://localhost:{port}")
            print("="*60)
            print("")
            
            httpd.serve_forever()
        
        # Start server in a separate thread
        server_thread = threading.Thread(target=run_server)
        server_thread.daemon = True
        server_thread.start()
        
        logger.info(f"UI dashboard available at http://localhost:{port}")
        return True
    except Exception as e:
        logger.error(f"Failed to start UI server: {str(e)}")
        return False

def initialize_knowledge():
    """Initialize the knowledge manager"""
    try:
        from core import knowledge_manager
        from memory import logger as memory_logger
        
        # Initialize knowledge manager
        km = knowledge_manager.get_knowledge_manager()
        
        # Initialize brain
        from core import brain
        brain_instance = brain.get_brain()
        
        # Log initialization
        memory_logger.log_event("system", "NovaOps initialized", {
            "timestamp": datetime.now().isoformat(),
            "modules": list(brain_instance.agents.keys())
        })
        
        # Initialize agents
        from agents import ai_monitor, app_health, bug_tracker, task_master
        
        return True
    except Exception as e:
        print(f"❌ Failed to initialize knowledge: {str(e)}")
        return False

def start_discord_bot():
    """Start the Discord bot integration"""
    try:
        print("\n🤖 Starting Discord bot...")
        from discord import client
        # Discord bot will run in its own thread/process
        return True
    except Exception as e:
        print(f"❌ Failed to start Discord bot: {str(e)}")
        return False

def start_automations():
    """Start automated tasks and schedulers"""
    try:
        print("\n⚙️ Starting automations...")
        from automations import scheduler, daily_report, bug_sync
        
        # Initialize scheduler
        scheduler.start()
        
        # Schedule daily reports
        daily_report.schedule_reports()
        
        # Start bug sync
        bug_sync.start_sync()
        
        return True
    except Exception as e:
        print(f"❌ Failed to start automations: {str(e)}")
        return False

def main():
    """Main entry point for the NovaOps launcher"""
    parser = argparse.ArgumentParser(description="NovaOps Launcher")
    parser.add_argument("--no-greeting", action="store_true", help="Disable spoken greeting")
    parser.add_argument("--debug", action="store_true", help="Enable debug logging")
    parser.add_argument("--ui", action="store_true", help="Start the UI dashboard server")
    parser.add_argument("--discord", action="store_true", help="Start the Discord bot")
    args = parser.parse_args()
    
    # Set debug logging if requested
    if args.debug:
        logging.getLogger().setLevel(logging.DEBUG)
        logger.debug("Debug logging enabled")
    
    # Print banner
    print(BANNER)
    
    # Check knowledge base
    logger.info("Checking knowledge base...")
    if not check_knowledge_base():
        logger.warning("Knowledge base validation issues. Some features may not work properly.")
    
    # Import all components
    logger.info("Importing components...")
    components = import_components()
    
    # Create initial snapshot
    create_initial_snapshot(components)
    
    # Start UI server if requested
    if args.ui:
        ui_started = start_ui_server()
        if ui_started:
            logger.info("UI server started successfully")
        else:
            logger.warning("UI server failed to start")
    
    # Start Discord bot if requested
    if args.discord and "discord" in components:
        try:
            logger.info("Starting Discord bot...")
            components["discord"].start_bot()
        except Exception as e:
            logger.error(f"Failed to start Discord bot: {str(e)}")
    
    # Start automations
    if "automations" in components and "scheduler" in components["automations"]:
        try:
            logger.info("Starting automations scheduler...")
            components["automations"]["scheduler"].start_scheduler()
        except Exception as e:
            logger.error(f"Failed to start automations: {str(e)}")
    
    # Update system state
    if "memory" in components:
        try:
            components["memory"].update_system_state({
                "system_mode": "operational",
                "startup_complete": True,
                "startup_time": datetime.now().isoformat()
            })
        except Exception as e:
            logger.error(f"Failed to update system state: {str(e)}")
    
    # Speak greeting if enabled
    if not args.no_greeting:
        greeting = "NovaOps initialized and ready for operation."
        speak_greeting(greeting)
    
    logger.info("NovaOps initialization complete. System is operational.")
    
    # Keep the script running
    try:
        logger.info("Press Ctrl+C to exit...")
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("Shutting down NovaOps...")
        
        # Log shutdown
        if "memory" in components:
            try:
                components["memory"].log_activity(
                    "system_shutdown",
                    {"status": "user_initiated"},
                    user_id="system"
                )
            except Exception as e:
                logger.error(f"Failed to log shutdown: {str(e)}")
        
        print("NovaOps shutdown complete.")

if __name__ == "__main__":
    main() 