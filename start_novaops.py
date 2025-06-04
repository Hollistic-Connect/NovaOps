#!/usr/bin/env python3
"""
NovaOps Startup Script

Launches all NovaOps components:
1. Web Dashboard
2. Optional: WebSocket server
"""

import os
import sys
import subprocess
import time
import threading
import signal
from pathlib import Path
import psutil
import argparse

# Process tracking
running_processes = []

def print_banner():
    """Print NovaOps banner"""
    banner = r"""
    ╔══════════════════════════════════════════════════════════╗
    ║                                                          ║
    ║  ███╗   ██╗ ██████╗ ██╗   ██╗ █████╗  ██████╗ ██████╗ ███████╗ ║
    ║  ████╗  ██║██╔═══██╗██║   ██║██╔══██╗██╔═══██╗██╔══██╗██╔════╝ ║
    ║  ██╔██╗ ██║██║   ██║██║   ██║███████║██║   ██║██████╔╝███████╗ ║
    ║  ██║╚██╗██║██║   ██║██║   ██║██╔══██║██║   ██║██╔═══╝ ╚════██║ ║
    ║  ██║ ╚████║╚██████╔╝ ╚████╔╝ ██║  ██║╚██████╔╝██║     ███████║ ║
    ║  ╚═╝  ╚═══╝ ╚═════╝   ╚═══╝  ╚═╝  ╚═╝ ╚═════╝ ╚═╝     ╚══════╝ ║
    ║                                                          ║
    ║           MystiConnect Autonomous Executive System        ║
    ╚══════════════════════════════════════════════════════════╝
    """
    print(banner)

def check_dependencies():
    """Check if all required dependencies are installed"""
    print("\n🔧 Pre-flight checks...")
    print("🔍 Checking dependencies...")
    
    checks = {
        "Web Dashboard": ["flask", "flask_socketio"],
        "Local LLM": ["llama_cpp_python"],
        "WebSocket Server": ["websockets", "aiofiles"]
    }
    
    all_good = True
    for component, deps in checks.items():
        missing = []
        for dep in deps:
            try:
                __import__(dep.replace("_", "-"))
            except ImportError:
                missing.append(dep)
        
        if missing:
            print(f"❌ {component}: Missing {', '.join(missing)}")
            all_good = False
        else:
            print(f"✅ {component} dependencies installed")
    
    # Check LLM model
    model_path = Path("models/mistral-7b-instruct-v0.1.Q4_K_M.gguf")
    if model_path.exists():
        size = model_path.stat().st_size / (1024**3)
        print(f"✅ Mistral 7B model found ({size:.1f} GB)")
    else:
        print("⚠️ Mistral 7B model not found (AI features limited)")
    
    return all_good

def start_process(name: str, command: list, cwd: str = None):
    """Start a process and track it"""
    try:
        # Use CREATE_NEW_CONSOLE on Windows to prevent output mixing
        if sys.platform == 'win32':
            process = subprocess.Popen(
                command,
                cwd=cwd,
                creationflags=subprocess.CREATE_NEW_CONSOLE
            )
        else:
            process = subprocess.Popen(command, cwd=cwd)
        
        running_processes.append({
            "name": name,
            "process": process,
            "pid": process.pid
        })
        
        print(f"✅ {name} started (PID: {process.pid})")
        return process
    except Exception as e:
        print(f"❌ Failed to start {name}: {e}")
        return None

def monitor_processes():
    """Monitor running processes and restart if needed"""
    while True:
        for proc_info in running_processes[:]:
            proc = proc_info["process"]
            if proc.poll() is not None:
                # Process has terminated
                print(f"\n⚠️ {proc_info['name']} stopped unexpectedly (exit code: {proc.returncode})")
                running_processes.remove(proc_info)
        
        if not running_processes:
            print("\n❌ All processes have stopped")
            break
        
        time.sleep(5)

def stop_all():
    """Stop all running processes"""
    print("\n🛑 Stopping all processes...")
    
    for proc_info in running_processes:
        try:
            proc = proc_info["process"]
            proc.terminate()
            proc.wait(timeout=5)
            print(f"✅ {proc_info['name']} stopped")
        except subprocess.TimeoutExpired:
            proc.kill()
            print(f"⚠️ {proc_info['name']} force killed")
        except Exception as e:
            print(f"❌ Error stopping {proc_info['name']}: {e}")

def signal_handler(sig, frame):
    """Handle Ctrl+C"""
    stop_all()
    print("\n👋 NovaOps shutdown complete")
    sys.exit(0)

def main():
    """Main startup function"""
    parser = argparse.ArgumentParser(description="Start NovaOps components")
    parser.add_argument('--no-dashboard', action='store_true', help='Skip web dashboard')
    parser.add_argument('--no-websocket', action='store_true', help='Skip WebSocket server')
    parser.add_argument('--debug', action='store_true', help='Enable debug mode')
    args = parser.parse_args()
    
    print_banner()
    
    # Check dependencies
    if not check_dependencies():
        print("\n⚠️ Some dependencies are missing. The system may not work properly.")
        response = input("Continue anyway? (y/n): ")
        if response.lower() != 'y':
            return
    
    print("\n✅ Pre-flight checks complete")
    
    # Set up signal handler
    signal.signal(signal.SIGINT, signal_handler)
    
    print("\n🚀 Starting NovaOps components...")
    
    # Start Web Dashboard
    if not args.no_dashboard:
        print("\n🚀 Starting Web Dashboard...")
        dashboard_proc = start_process(
            "Web Dashboard",
            [sys.executable, "web_dashboard.py"],
            cwd=os.getcwd()
        )
        if dashboard_proc:
            print("🌐 Web Dashboard: http://localhost:5000")
        time.sleep(2)  # Give it time to start
    
    print("\n" + "="*60)
    print("✨ NovaOps is running!")
    print("="*60)
    print("\n📊 Web Dashboard: http://localhost:5000")
    print("\n📌 Commands:")
    print("  • Press Ctrl+C to stop all components")
    print("  • Check logs in terminal for details")
    print("  • Run 'python test_novaops_full.py' to test system")
    print("\n💡 Tips:")
    print("  • Monitor system at http://localhost:5000")
    
    # Monitor processes
    try:
        monitor_processes()
    except KeyboardInterrupt:
        pass
    
    stop_all()

if __name__ == "__main__":
    main() 