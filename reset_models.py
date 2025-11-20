#!/usr/bin/env python3
"""
Reset model files to fix label compatibility issues
"""

import os
import sys
import shutil
import subprocess

def main():
    print("🔄 Resetting Model Files")
    print("=" * 30)
    
    # Remove existing model files
    model_files = [
        "backend/emotion_model.joblib",
        "backend/label_encoder.joblib"
    ]
    
    print("1. Removing existing model files...")
    for file in model_files:
        if os.path.exists(file):
            os.remove(file)
            print(f"   ✅ Removed {file}")
        else:
            print(f"   ℹ️  {file} not found")
    
    # Remove backup files too
    backup_dir = "backend/model_backup"
    if os.path.exists(backup_dir):
        shutil.rmtree(backup_dir)
        print(f"   ✅ Removed backup directory")
    
    print("\n2. Creating new compatible model files...")
    try:
        os.chdir("backend")
        
        # Create new model files
        subprocess.run([sys.executable, "fix_numpy_compatibility.py"], check=True)
        
        os.chdir("..")
        print("   ✅ New model files created successfully")
        
    except subprocess.CalledProcessError as e:
        print(f"   ❌ Failed to create model files: {e}")
        return False
    
    print("\n3. Testing model files...")
    try:
        os.chdir("backend")
        
        # Test loading the files
        import joblib
        model = joblib.load("emotion_model.joblib")
        le = joblib.load("label_encoder.joblib")
        
        # Test prediction
        import numpy as np
        n_features = 36
        test_features = np.random.randn(1, n_features)
        prediction = model.predict(test_features)[0]
        emotion = le.inverse_transform([prediction])[0]
        
        print(f"   ✅ Model test successful - predicted: {emotion}")
        
        os.chdir("..")
        
    except Exception as e:
        print(f"   ❌ Model test failed: {e}")
        return False
    
    print("\n🎉 Model files reset successfully!")
    print("   You can now run: python start_system.py")
    
    return True

if __name__ == "__main__":
    main()
