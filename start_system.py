#!/usr/bin/env python3
"""
Complete startup script for the Real-Time Learner Feedback System
Starts both backend and frontend servers
"""

import subprocess
import sys
import os
import time
import threading
import webbrowser
from pathlib import Path

def print_banner():
    """Print system banner."""
    banner = """
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║        Real-Time Learner Feedback System                     ║
    ║        AI-Powered Learning Analytics                          ║
    ║                                                              ║
    ║        🧠 Facial Emotion Recognition                         ║
    ║        👁️  Gaze Tracking & Focus Monitoring                  ║
    ║        📊 Real-time Analytics Dashboard                      ║
    ║        📄 Automated PDF Reports                              ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)

def check_requirements():
    """Check if required software is installed."""
    print("🔍 Checking system requirements...")
    
    # Check Python
    try:
        python_version = sys.version_info
        if python_version.major < 3 or (python_version.major == 3 and python_version.minor < 8):
            print("❌ Python 3.8+ is required")
            return False
        print(f"✅ Python {python_version.major}.{python_version.minor}.{python_version.micro}")
    except Exception as e:
        print(f"❌ Python check failed: {e}")
        return False
    
    # Check Node.js
    try:
        result = subprocess.run(["node", "--version"], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ Node.js {result.stdout.strip()}")
        else:
            print("❌ Node.js is not installed")
            return False
    except FileNotFoundError:
        print("❌ Node.js is not installed")
        return False
    
    # Check npm
    try:
        result = subprocess.run(["npm", "--version"], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ npm {result.stdout.strip()}")
        else:
            print("❌ npm is not installed")
            return False
    except FileNotFoundError:
        print("❌ npm is not installed")
        return False
    
    return True

def install_backend_dependencies():
    """Install backend Python dependencies."""
    print("\n📦 Installing backend dependencies...")
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-r", "backend/requirements.txt"
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print("✅ Backend dependencies installed")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install backend dependencies: {e}")
        return False

def install_frontend_dependencies():
    """Install frontend Node.js dependencies."""
    print("\n📦 Installing frontend dependencies...")
    try:
        subprocess.check_call([
            "npm", "install"
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print("✅ Frontend dependencies installed")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install frontend dependencies: {e}")
        return False

def start_backend():
    """Start the FastAPI backend server."""
    print("\n🚀 Starting backend server...")
    try:
        os.chdir("backend")
        process = subprocess.Popen([sys.executable, "main.py"])
        os.chdir("..")
        return process
    except Exception as e:
        print(f"❌ Failed to start backend: {e}")
        return None

def start_frontend():
    """Start the Next.js frontend server."""
    print("\n🚀 Starting frontend server...")
    try:
        process = subprocess.Popen(["npm", "run", "dev"])
        return process
    except Exception as e:
        print(f"❌ Failed to start frontend: {e}")
        return None

def wait_for_servers():
    """Wait for servers to start and open browser."""
    print("\n⏳ Waiting for servers to start...")
    time.sleep(10)  # Give servers time to start
    
    print("\n🌐 Opening browser...")
    try:
        webbrowser.open("http://localhost:3000")
        print("✅ Browser opened to http://localhost:3000")
    except Exception as e:
        print(f"⚠️  Could not open browser automatically: {e}")
        print("   Please manually open http://localhost:3000")

def main():
    """Main startup function."""
    print_banner()
    
    # Check requirements
    if not check_requirements():
        print("\n❌ System requirements not met. Please install missing software.")
        sys.exit(1)
    
    # Install dependencies
    if not install_backend_dependencies():
        print("\n❌ Failed to install backend dependencies.")
        sys.exit(1)
    
    if not install_frontend_dependencies():
        print("\n❌ Failed to install frontend dependencies.")
        sys.exit(1)
    
    # Start servers
    backend_process = start_backend()
    if not backend_process:
        print("\n❌ Failed to start backend server.")
        sys.exit(1)
    
    frontend_process = start_frontend()
    if not frontend_process:
        print("\n❌ Failed to start frontend server.")
        backend_process.terminate()
        sys.exit(1)
    
    # Wait and open browser
    wait_for_servers()
    
    print("\n🎉 System is running!")
    print("   Frontend: http://localhost:3000")
    print("   Backend API: http://localhost:8000")
    print("   API Docs: http://localhost:8000/docs")
    print("\n   Press Ctrl+C to stop all servers")
    
    try:
        # Wait for processes
        backend_process.wait()
        frontend_process.wait()
    except KeyboardInterrupt:
        print("\n\n🛑 Stopping servers...")
        backend_process.terminate()
        frontend_process.terminate()
        print("✅ Servers stopped")

if __name__ == "__main__":
    main()
