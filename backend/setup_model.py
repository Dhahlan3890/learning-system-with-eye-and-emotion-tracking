#!/usr/bin/env python3
"""
Setup script to help configure the emotion recognition model
"""

import os
import sys
import joblib
import numpy as np
from pathlib import Path

def create_demo_model():
    """Create a demo model for testing when real model is not available."""
    print("Creating demo emotion recognition model...")
    
    # Create a simple demo model
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.preprocessing import LabelEncoder
    
    # Demo emotions - using a consistent set that matches common emotion recognition datasets
    emotions = ['happy', 'sad', 'angry', 'fearful', 'surprised', 'disgusted', 'neutral']
    
    # Create dummy training data
    n_samples = 1000
    n_features = 36  # Number of features from your FEATURE_ORDER
    
    # Generate random features
    X = np.random.randn(n_samples, n_features)
    y = np.random.choice(emotions, n_samples)
    
    # Train a simple model
    model = RandomForestClassifier(n_estimators=10, random_state=42)
    model.fit(X, y)
    
    # Create label encoder
    le = LabelEncoder()
    le.fit(emotions)
    
    # Save model and encoder
    model_path = "emotion_model.joblib"
    labels_path = "label_encoder.joblib"
    
    joblib.dump(model, model_path)
    joblib.dump(le, labels_path)
    
    print(f"✅ Demo model saved to {model_path}")
    print(f"✅ Demo label encoder saved to {labels_path}")
    print("   This is a demo model for testing. Replace with your trained model for production use.")
    
    return model_path, labels_path

def check_model_files():
    """Check if model files exist and are valid."""
    model_path = "emotion_model.joblib"
    labels_path = "label_encoder.joblib"
    
    if not os.path.exists(model_path):
        print(f"❌ Model file not found: {model_path}")
        return False
    
    if not os.path.exists(labels_path):
        print(f"❌ Label encoder file not found: {labels_path}")
        return False
    
    try:
        # Test loading the files
        model = joblib.load(model_path)
        le = joblib.load(labels_path)
        
        print(f"✅ Model loaded successfully from {model_path}")
        print(f"✅ Label encoder loaded successfully from {labels_path}")
        
        # Test prediction
        n_features = 36  # From your FEATURE_ORDER
        test_features = np.random.randn(1, n_features)
        prediction = model.predict(test_features)[0]
        emotion = le.inverse_transform([prediction])[0]
        
        print(f"✅ Model test prediction: {emotion}")
        return True
        
    except Exception as e:
        print(f"❌ Error loading model files: {e}")
        return False

def main():
    """Main setup function."""
    print("🔧 Emotion Recognition Model Setup")
    print("=" * 40)
    
    # Check if model files exist
    if check_model_files():
        print("\n🎉 Model files are ready!")
        return
    
    print("\n📝 No valid model files found.")
    print("Options:")
    print("1. Create demo model for testing")
    print("2. Place your trained model files in this directory")
    print("3. Exit")
    
    choice = input("\nEnter your choice (1-3): ").strip()
    
    if choice == "1":
        create_demo_model()
        print("\n🎉 Demo model created! You can now run the backend.")
    elif choice == "2":
        print("\n📁 Please place your model files in this directory:")
        print("   - emotion_model.joblib")
        print("   - label_encoder.joblib")
        print("\nThen run this script again to verify.")
    elif choice == "3":
        print("👋 Goodbye!")
        sys.exit(0)
    else:
        print("❌ Invalid choice. Please run the script again.")
        sys.exit(1)

if __name__ == "__main__":
    main()
