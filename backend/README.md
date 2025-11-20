# Backend - Real-Time Learner Feedback System

This backend provides the FastAPI server with emotion recognition, gaze tracking, and session management capabilities.

## 🚀 Quick Start

### Option 1: Automatic Setup
```bash
# From project root
python start_backend.py

# Or directly from backend directory
cd backend
python start_with_model.py
```

### Option 2: Manual Setup
```bash
cd backend
pip install -r requirements.txt
python setup_model.py  # Set up model files
python main.py         # Start server
```

## 🧠 Emotion Recognition Setup

### Using Your Trained Model
1. Place your model files in the `backend/` directory:
   - `emotion_model.joblib` - Your trained emotion recognition model
   - `label_encoder.joblib` - Your label encoder

2. The system will automatically detect and use your model.

### Using Demo Model
If you don't have a trained model yet, the system will create a demo model for testing:
```bash
cd backend
python setup_model.py
```

## 📁 File Structure

```
backend/
├── main.py                    # Main FastAPI application
├── live_emotion_inference.py  # Your emotion recognition module
├── setup_model.py            # Model setup script
├── start_with_model.py       # Backend startup with model setup
├── demo_data.py              # Demo data generator
├── requirements.txt          # Python dependencies
└── README.md                 # This file
```

## 🔧 Configuration

### Environment Variables
You can configure the backend using environment variables:

```bash
# Model paths
export MODEL_PATH="path/to/your/emotion_model.joblib"
export LABELS_PATH="path/to/your/label_encoder.joblib"

# Camera settings
export CAM_INDEX="0"  # Camera index (default: 0)

# Processing settings
export SMOOTH_WINDOW="10"  # Temporal smoothing window
export GAZE_CHECK_INTERVAL="8"  # Gaze check interval in minutes
export FOCUS_ALERT_THRESHOLD="8"  # Focus alert threshold in minutes
```

### Model Integration
The backend integrates with your emotion recognition system:

1. **Feature Extraction**: Uses your `compute_features()` function
2. **Feature Vectorization**: Uses your `vectorize_features()` function  
3. **Model Prediction**: Uses your trained model and label encoder
4. **Temporal Smoothing**: Applies smoothing to reduce prediction noise

## 📊 API Endpoints

### Session Management
- `POST /sessions/start` - Start a new learning session
- `POST /sessions/end` - End a session
- `GET /sessions/{session_id}` - Get session data
- `GET /sessions/{session_id}/report` - Generate PDF report

### Real-time Data
- `GET /video_feed` - MJPEG video stream with emotion overlays
- `WebSocket /ws` - Real-time emotion data
- `WebSocket /ws/{session_id}` - Session-specific updates

### Data Updates
- `POST /sessions/{session_id}/gaze` - Update gaze tracking
- `POST /sessions/{session_id}/emotion` - Update emotion data

## 🎯 Features

### Emotion Recognition
- Real-time facial emotion analysis
- 36 detailed facial features
- Temporal smoothing for stable predictions
- Confidence scoring

### Gaze Tracking
- Smart 8-minute interval checks
- Focus alert system
- Attention monitoring

### Session Management
- Complete session lifecycle
- Real-time analytics
- PDF report generation

### WebSocket Communication
- Real-time emotion streaming
- Session updates
- Focus alerts

## 🔍 Troubleshooting

### Model Loading Issues
```bash
# Check if model files exist
ls -la *.joblib

# Test model loading
python -c "import joblib; print('Model:', joblib.load('emotion_model.joblib')); print('Labels:', joblib.load('label_encoder.joblib'))"
```

### Camera Issues
```bash
# Test camera access
python -c "import cv2; cap = cv2.VideoCapture(0); print('Camera available:', cap.isOpened())"
```

### Dependencies
```bash
# Install missing dependencies
pip install -r requirements.txt

# Check installation
python -c "import fastapi, cv2, mediapipe, joblib, numpy; print('All dependencies OK')"
```

## 📈 Performance

### Optimization Tips
1. **Model Size**: Use smaller models for faster inference
2. **Frame Rate**: Adjust processing frequency as needed
3. **Smoothing Window**: Tune temporal smoothing for your use case
4. **Camera Resolution**: Lower resolution for better performance

### Monitoring
- Check FPS in video feed overlay
- Monitor WebSocket connection status
- Review session analytics

## 🛠️ Development

### Adding New Features
1. Update the FastAPI routes in `main.py`
2. Add new Pydantic models for data validation
3. Update WebSocket handlers for real-time features
4. Test with the frontend application

### Debugging
```bash
# Enable debug mode
export DEBUG=1
python main.py

# Check logs
tail -f logs/backend.log
```

## 📝 Notes

- The system works with or without a trained model
- Demo mode provides random emotions for testing
- All facial data is processed locally
- No data is stored permanently
- WebSocket connections are managed automatically

## 🤝 Support

For issues and questions:
1. Check the troubleshooting section
2. Review the API documentation at `http://localhost:8000/docs`
3. Check the logs for error messages
4. Ensure all dependencies are installed correctly
