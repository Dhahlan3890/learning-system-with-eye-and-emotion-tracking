#!/usr/bin/env python3
"""
Startup script that handles model setup and starts the backend
"""

import os
import sys
import subprocess
from pathlib import Path

def check_model_files():
    """Check if model files exist and are compatible."""
    model_path = "emotion_model.joblib"
    labels_path = "label_encoder.joblib"
    
    if not (os.path.exists(model_path) and os.path.exists(labels_path)):
        return False
    
    # Check if files are compatible
    try:
        import joblib
        joblib.load(model_path)
        joblib.load(labels_path)
        return True
    except Exception as e:
        print(f"⚠️  Model files exist but have compatibility issues: {e}")
        return False

def setup_model():
    """Set up the model files."""
    print("🔧 Setting up emotion recognition model...")
    
    # First try to fix NumPy compatibility issues
    print("🔧 Checking for NumPy compatibility issues...")
    try:
        subprocess.run([sys.executable, "fix_numpy_compatibility.py"], check=True)
        print("✅ NumPy compatibility check completed")
    except subprocess.CalledProcessError:
        print("⚠️  NumPy compatibility fix failed, trying standard setup...")
    
    # Then try standard setup
    try:
        subprocess.run([sys.executable, "setup_model.py"], check=True)
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to set up model")
        return False

def start_backend():
    """Start the FastAPI backend."""
    print("🚀 Starting backend server...")
    try:
        subprocess.run([sys.executable, "main.py"])
    except KeyboardInterrupt:
        print("\n🛑 Backend stopped")
    except Exception as e:
        print(f"❌ Error starting backend: {e}")

def main():
    """Main function."""
    print("🧠 Real-Time Learner Feedback System - Backend")
    print("=" * 50)
    
    # Check if model files exist
    if not check_model_files():
        print("📝 Model files not found. Setting up...")
        if not setup_model():
            print("❌ Failed to set up model. Exiting.")
            sys.exit(1)
    else:
        print("✅ Model files found")
    
    # Start the backend
    start_backend()

if __name__ == "__main__":
    main()
