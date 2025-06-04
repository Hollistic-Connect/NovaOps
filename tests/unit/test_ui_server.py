"""
Simple HTTP server for NovaOps UI
"""

import os
import sys
import http.server
import socketserver
import logging
import socket
import time
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger('test_ui_server')

# UI server port
PORT = 8080

def is_port_in_use(port):
    """Check if a port is in use"""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(('localhost', port)) == 0

def start_ui_server():
    """Start a simple HTTP server for the NovaOps UI"""
    
    # Get UI directory
    current_dir = os.path.dirname(os.path.abspath(__file__))
    ui_dir = os.path.join(current_dir, "NovaOps", "ui")
    
    if not os.path.exists(ui_dir):
        logger.error(f"UI directory not found at {ui_dir}")
        return False
    
    logger.info(f"Starting UI server from directory: {ui_dir}")
    
    # Define handler
    class NovaOpsUIHandler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=ui_dir, **kwargs)
            
        def log_message(self, format, *args):
            logger.info(f"UI Server: {format % args}")
    
    # Find an available port
    port = PORT
    max_attempts = 3
    for attempt in range(max_attempts):
        if is_port_in_use(port):
            logger.warning(f"Port {port} is already in use, trying next port...")
            port += 1
        else:
            break
    
    if is_port_in_use(port):
        logger.error(f"All ports from {PORT} to {port} are in use")
        return False
    
    # Allow socket reuse to avoid "address already in use" errors
    socketserver.TCPServer.allow_reuse_address = True
    
    # Try to create the server
    try:
        httpd = socketserver.TCPServer(("0.0.0.0", port), NovaOpsUIHandler)
        logger.info(f"UI server running at http://localhost:{port}")
        
        # Print a message to make it easy to find the URL
        print("")
        print("="*60)
        print(f"NovaOps UI available at: http://localhost:{port}")
        print("="*60)
        print("")
        
        httpd.serve_forever()
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
        return True
    except Exception as e:
        logger.error(f"Failed to start UI server: {str(e)}")
        return False

if __name__ == "__main__":
    logger.info("Starting NovaOps UI test server")
    
    # Kill any existing server on the port
    if is_port_in_use(PORT):
        logger.warning(f"Port {PORT} is already in use, attempting to kill existing server...")
        os.system(f"powershell -Command \"Stop-Process -Id (Get-NetTCPConnection -LocalPort {PORT}).OwningProcess -Force\" 2>NUL")
        time.sleep(2)  # Wait for port to be released
    
    start_ui_server() 