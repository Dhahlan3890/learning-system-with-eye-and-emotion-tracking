#!/usr/bin/env python3
"""
Startup script for the Real-Time Learner Feedback System Backend
"""

import subprocess
import sys
import os

def install_requirements():
    """Install required packages."""
    print("Installing backend requirements...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "backend/requirements.txt"])
        print("✅ Backend requirements installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing requirements: {e}")
        return False
    return True

def start_backend():
    """Start the FastAPI backend server."""
    print("Starting FastAPI backend server...")
    try:
        os.chdir("backend")
        subprocess.run([sys.executable, "start_with_model.py"])
    except KeyboardInterrupt:
        print("\n🛑 Backend server stopped")
    except Exception as e:
        print(f"❌ Error starting backend: {e}")

if __name__ == "__main__":
    print("🚀 Real-Time Learner Feedback System Backend")
    print("=" * 50)
    
    if install_requirements():
        start_backend()
    else:
        print("❌ Failed to install requirements. Please check your Python environment.")
        sys.exit(1)
