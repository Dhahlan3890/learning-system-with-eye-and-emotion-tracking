#!/usr/bin/env python3
"""
Environment setup script for the Real-Time Learner Feedback System
"""

import os
import sys
import subprocess
import platform
from pathlib import Path

def print_header():
    """Print setup header."""
    print("=" * 60)
    print("    Real-Time Learner Feedback System - Setup")
    print("=" * 60)
    print()

def check_python_version():
    """Check Python version."""
    print("🐍 Checking Python version...")
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print(f"❌ Python {version.major}.{version.minor} is not supported")
        print("   Please install Python 3.8 or higher")
        return False
    print(f"✅ Python {version.major}.{version.minor}.{version.micro}")
    return True

def check_node_version():
    """Check Node.js version."""
    print("\n📦 Checking Node.js version...")
    try:
        result = subprocess.run(["node", "--version"], capture_output=True, text=True)
        if result.returncode == 0:
            version = result.stdout.strip()
            print(f"✅ Node.js {version}")
            return True
        else:
            print("❌ Node.js not found")
            return False
    except FileNotFoundError:
        print("❌ Node.js not found")
        return False

def check_npm_version():
    """Check npm version."""
    print("\n📦 Checking npm version...")
    try:
        result = subprocess.run(["npm", "--version"], capture_output=True, text=True)
        if result.returncode == 0:
            version = result.stdout.strip()
            print(f"✅ npm {version}")
            return True
        else:
            print("❌ npm not found")
            return False
    except FileNotFoundError:
        print("❌ npm not found")
        return False

def create_directories():
    """Create necessary directories."""
    print("\n📁 Creating directories...")
    directories = [
        "backend/logs",
        "backend/models",
        "backend/reports",
        "public",
        "lib"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✅ Created {directory}")

def create_env_file():
    """Create environment file."""
    print("\n🔧 Creating environment file...")
    env_content = """# Real-Time Learner Feedback System Environment Variables

# Backend Configuration
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8000
DEBUG=False

# Frontend Configuration
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000

# Model Configuration
MODEL_PATH=backend/models/emotion_model.joblib
LABELS_PATH=backend/models/label_encoder.joblib

# Camera Configuration
CAM_INDEX=0
SMOOTH_WINDOW=10

# Gaze Tracking Configuration
GAZE_CHECK_INTERVAL=8
FOCUS_ALERT_THRESHOLD=8
"""
    
    with open(".env", "w") as f:
        f.write(env_content)
    print("✅ Created .env file")

def install_python_dependencies():
    """Install Python dependencies."""
    print("\n📦 Installing Python dependencies...")
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-r", "backend/requirements.txt"
        ])
        print("✅ Python dependencies installed")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install Python dependencies: {e}")
        return False

def install_node_dependencies():
    """Install Node.js dependencies."""
    print("\n📦 Installing Node.js dependencies...")
    try:
        subprocess.check_call(["npm", "install"])
        print("✅ Node.js dependencies installed")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install Node.js dependencies: {e}")
        return False

def create_gitignore():
    """Create .gitignore file."""
    print("\n📝 Creating .gitignore...")
    gitignore_content = """# Dependencies
node_modules/
__pycache__/
*.pyc
*.pyo
*.pyd
.Python
env/
venv/
.venv/

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Logs
*.log
logs/

# Models and data
*.joblib
*.pkl
*.h5
*.model

# Reports
reports/
*.pdf

# Environment
.env
.env.local
.env.development.local
.env.test.local
.env.production.local

# Next.js
.next/
out/

# Python
*.egg-info/
dist/
build/
"""
    
    with open(".gitignore", "w") as f:
        f.write(gitignore_content)
    print("✅ Created .gitignore")

def print_next_steps():
    """Print next steps."""
    print("\n" + "=" * 60)
    print("🎉 Setup Complete!")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Start the system:")
    print("   python start_system.py")
    print("\n2. Or start components separately:")
    print("   Backend:  python start_backend.py")
    print("   Frontend: python start_frontend.py")
    print("\n3. Access the application:")
    print("   Frontend: http://localhost:3000")
    print("   Backend:  http://localhost:8000")
    print("   API Docs: http://localhost:8000/docs")
    print("\n4. For development:")
    print("   - Place your emotion recognition model files in backend/models/")
    print("   - Update backend/main.py with your model paths")
    print("   - Configure camera settings as needed")
    print("\n" + "=" * 60)

def main():
    """Main setup function."""
    print_header()
    
    # Check requirements
    if not check_python_version():
        sys.exit(1)
    
    if not check_node_version():
        print("\n❌ Node.js is required. Please install Node.js 16+ from https://nodejs.org/")
        sys.exit(1)
    
    if not check_npm_version():
        print("\n❌ npm is required. Please install npm.")
        sys.exit(1)
    
    # Setup environment
    create_directories()
    create_env_file()
    create_gitignore()
    
    # Install dependencies
    if not install_python_dependencies():
        print("\n❌ Failed to install Python dependencies")
        sys.exit(1)
    
    if not install_node_dependencies():
        print("\n❌ Failed to install Node.js dependencies")
        sys.exit(1)
    
    print_next_steps()

if __name__ == "__main__":
    main()
