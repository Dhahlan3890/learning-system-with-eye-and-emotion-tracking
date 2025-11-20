#!/usr/bin/env python3
"""
Quick fix for NumPy compatibility issue
"""

import os
import sys
import subprocess

def main():
    print("🔧 Quick Fix for NumPy Compatibility Issue")
    print("=" * 50)
    
    print("1. Removing incompatible model files...")
    model_files = ["backend/emotion_model.joblib", "backend/label_encoder.joblib"]
    
    for file in model_files:
        if os.path.exists(file):
            os.remove(file)
            print(f"   ✅ Removed {file}")
        else:
            print(f"   ℹ️  {file} not found")
    
    print("\n2. Installing/updating NumPy...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "--upgrade", "numpy>=1.24.0,<2.0.0"], check=True)
        print("   ✅ NumPy updated successfully")
    except subprocess.CalledProcessError as e:
        print(f"   ❌ Failed to update NumPy: {e}")
        return False
    
    print("\n3. Creating new compatible model files...")
    try:
        os.chdir("backend")
        subprocess.run([sys.executable, "fix_numpy_compatibility.py"], check=True)
        os.chdir("..")
        print("   ✅ New model files created")
    except subprocess.CalledProcessError as e:
        print(f"   ❌ Failed to create model files: {e}")
        return False
    
    print("\n🎉 NumPy compatibility issue fixed!")
    print("   You can now run: python start_system.py")
    
    return True

if __name__ == "__main__":
    main()
