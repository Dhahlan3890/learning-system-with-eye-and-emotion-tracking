#!/usr/bin/env python3
"""
Startup script for the Real-Time Learner Feedback System Frontend
"""

import subprocess
import sys
import os

def install_dependencies():
    """Install frontend dependencies."""
    print("Installing frontend dependencies...")
    try:
        subprocess.check_call(["npm", "install"])
        print("✅ Frontend dependencies installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing dependencies: {e}")
        return False
    return True

def start_frontend():
    """Start the Next.js development server."""
    print("Starting Next.js development server...")
    try:
        subprocess.run(["npm", "run", "dev"])
    except KeyboardInterrupt:
        print("\n🛑 Frontend server stopped")
    except Exception as e:
        print(f"❌ Error starting frontend: {e}")

if __name__ == "__main__":
    print("🚀 Real-Time Learner Feedback System Frontend")
    print("=" * 50)
    
    if install_dependencies():
        start_frontend()
    else:
        print("❌ Failed to install dependencies. Please check your Node.js environment.")
        sys.exit(1)
