# Real-Time Learning Analytics System 🎓

A comprehensive AI-powered learning analytics platform with real-time emotion recognition, engagement tracking, and multi-role support for teachers and students.

## 🌟 Overview

This system revolutionizes online learning by providing real-time feedback on student engagement through facial emotion recognition and gaze tracking. Teachers can create live sessions, monitor multiple students simultaneously, and download detailed analytics reports, while students receive real-time feedback to improve their focus and engagement.

## 🎯 Key Features

### For Teachers 👨‍🏫

1. **Live Session Management**
   - Create live learning sessions with custom subjects
   - Generate unique 6-digit session codes for students
   - Set maximum student capacity
   - Real-time monitoring of all students
   
2. **Student Monitoring Dashboard**
   - View all connected students in real-time
   - Monitor individual student emotions and engagement levels
   - Track focus levels and attention metrics
   - Identify students needing attention

3. **Analytics & Reports**
   - Download comprehensive session reports (PDF)
   - Individual student performance reports
   - Engagement metrics and statistics
   - Session duration and participation tracking

4. **Real-Time Statistics**
   - Active student count
   - Average engagement levels
   - Highly engaged students count
   - Students needing attention

### For Students 👨‍🎓

1. **Easy Session Access**
   - Join sessions using simple 6-digit codes
   - Instant connection to live sessions
   - Camera permission management

2. **Real-Time Feedback**
   - Live emotion detection
   - Engagement level indicators (Active/Passive/Distracted)
   - Focus level percentage
   - Personal progress tracking

3. **Engagement Analytics**
   - Visual engagement charts
   - Real-time emotion display
   - Session duration tracking
   - Focus alerts and reminders

4. **Learning Enhancement**
   - Tips for better engagement
   - Focus improvement suggestions
   - Real-time behavioral insights

## 🏗️ Architecture

### Frontend (Next.js + TypeScript + Tailwind CSS)
```
components/
├── RoleSelection.tsx          # Choose Teacher or Student role
├── TeacherDashboard.tsx       # Teacher's control panel
├── StudentDashboard.tsx       # Student's learning interface
├── VideoFeed.tsx              # Real-time video with emotion overlay
├── EngagementIndicator.tsx    # Engagement analytics charts
├── GazeTracker.tsx           # Focus and attention monitoring
├── FocusAlert.tsx            # Alert system for focus loss
├── WelcomeScreen.tsx         # Name input screen
└── SessionHistory.tsx        # Past session records
```

### Backend (FastAPI + Python)
```
backend/
├── main.py                    # Main API with all endpoints
├── live_emotion_inference.py  # Emotion recognition ML model
├── emotion_model.joblib      # Trained emotion classifier
└── label_encoder.joblib      # Label encoder for emotions
```

## 🚀 Installation

### Prerequisites
- Python 3.8+
- Node.js 16+
- Webcam access
- Modern web browser

### Quick Start

1. **Clone the repository**
```bash
git clone <repository-url>
cd learning-analytics-system
```

2. **Backend Setup**
```bash
cd backend
pip install -r requirements.txt
python setup_model.py  # Set up emotion recognition model
python main.py         # Start backend server
```

3. **Frontend Setup**
```bash
npm install
npm run dev           # Start frontend development server
```

4. **Access the Application**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

## 📊 API Endpoints

### Teacher Endpoints
```
POST   /teacher/sessions/create                    # Create new live session
POST   /teacher/sessions/{session_id}/end          # End a session
GET    /teacher/sessions/{session_id}/report       # Download session report
GET    /teacher/sessions/{session_id}/students/{student_name}/report  # Student report
```

### Student Endpoints
```
POST   /student/sessions/join                      # Join session with code
POST   /student/sessions/{session_id}/update       # Update student stats
POST   /student/sessions/{session_id}/leave        # Leave session
```

### Legacy Endpoints (Backward Compatible)
```
POST   /sessions/start                            # Start individual session
POST   /sessions/end                              # End individual session
GET    /sessions/{session_id}                     # Get session data
GET    /video_feed                                # MJPEG video stream
```

### WebSocket Endpoints
```
WS     /ws                                        # Real-time emotion data
WS     /ws/{session_id}                          # Session-specific updates
WS     /ws/session/{session_id}                  # Teacher session monitoring
WS     /ws/student/{session_id}/{student_name}   # Student session connection
```

## 🎨 User Interface

### Role Selection Screen
- Modern, intuitive role selection
- Clear feature descriptions
- Visual distinction between roles

### Teacher Dashboard
- Live session status with real-time updates
- Session code display with copy functionality
- Student grid with individual metrics
- Statistical overview cards
- Quick access to reports

### Student Dashboard
- Session join interface
- Live video feed with emotion overlay
- Real-time engagement metrics
- Focus level indicators
- Helpful engagement tips

## 🧠 Emotion Recognition

### Supported Emotions
- Happy (Active engagement)
- Neutral (Passive engagement)
- Sad (Distracted)
- Angry (Distracted)
- Fearful (Distracted)
- Surprised (Passive)
- Disgusted (Distracted)

### Engagement Mapping
- **Active**: Happy, Excited, Focused emotions
- **Passive**: Neutral, Calm, Surprised emotions
- **Distracted**: Sad, Angry, Fearful, Disgusted emotions

## 📈 Analytics Features

### Teacher Analytics
- Real-time student monitoring
- Engagement distribution
- Focus level tracking
- Alert system for struggling students
- Comprehensive PDF reports

### Student Analytics
- Personal engagement timeline
- Emotion history
- Focus patterns
- Improvement suggestions

## 🔒 Privacy & Security

- **Local Processing**: All facial data processed locally
- **No Permanent Storage**: Emotion data not stored permanently
- **Session-Based**: Data exists only during active sessions
- **Secure WebSockets**: Real-time communication encrypted
- **Permission-Based**: Camera access requires explicit permission

## 🛠️ Technologies Used

### Frontend
- **Next.js 14**: React framework for production
- **TypeScript**: Type-safe development
- **Tailwind CSS**: Utility-first styling
- **Framer Motion**: Smooth animations
- **Recharts**: Data visualization
- **Lucide Icons**: Modern icon library

### Backend
- **FastAPI**: High-performance Python web framework
- **MediaPipe**: Google's ML solution for facial analysis
- **OpenCV**: Computer vision library
- **scikit-learn**: Machine learning models
- **ReportLab**: PDF generation
- **WebSockets**: Real-time bidirectional communication

## 🎓 Use Cases

1. **Online Classes**
   - Monitor student engagement during lectures
   - Identify when students lose focus
   - Provide real-time intervention

2. **Study Sessions**
   - Individual learning monitoring
   - Focus improvement tracking
   - Study habit analytics

3. **Tutoring**
   - One-on-one session monitoring
   - Personalized engagement feedback
   - Progress tracking over time

4. **Remote Learning**
   - Maintain classroom dynamics virtually
   - Equal attention to all students
   - Data-driven teaching improvements

## 📝 Workflow

### Teacher Workflow
1. Select "Teacher" role
2. Enter name
3. Create new session with subject name
4. Share 6-digit code with students
5. Monitor students as they join
6. Track real-time engagement
7. End session when complete
8. Download reports for analysis

### Student Workflow
1. Select "Student" role
2. Enter name
3. Input 6-digit session code
4. Allow camera access
5. Participate in learning session
6. Receive real-time feedback
7. Leave session when complete

## 🐛 Troubleshooting

### Camera Issues
- Ensure camera permissions granted
- Check camera not used by other applications
- Verify browser supports getUserMedia API

### Connection Issues
- Confirm backend running on port 8000
- Check firewall settings
- Verify WebSocket connection established

### Emotion Detection Issues
- Ensure good lighting conditions
- Face clearly visible to camera
- Check model files loaded correctly

## 🔮 Future Enhancements

- [ ] Multi-language support
- [ ] Mobile app versions
- [ ] Advanced analytics dashboard
- [ ] Integration with LMS platforms
- [ ] Screen sharing capabilities
- [ ] Breakout room support
- [ ] Quiz and polling features
- [ ] Attendance tracking
- [ ] Parent/Guardian access
- [ ] AI-powered teaching recommendations

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is licensed under the MIT License.

## 👥 Support

For issues and questions:
- Check the troubleshooting section
- Review API documentation at `/docs`
- Check backend logs for errors
- Ensure all dependencies installed

## 🌐 System Requirements

### Minimum Requirements
- **CPU**: Dual-core processor
- **RAM**: 4GB
- **Camera**: 720p webcam
- **Browser**: Chrome 90+, Firefox 88+, Edge 90+
- **Internet**: Stable broadband connection

### Recommended Requirements
- **CPU**: Quad-core processor
- **RAM**: 8GB+
- **Camera**: 1080p webcam
- **Browser**: Latest version of Chrome/Firefox/Edge
- **Internet**: High-speed broadband

## 🎯 Performance Optimization

- Emotion processing at ~10 FPS for optimal balance
- WebSocket updates optimized for minimal latency
- Temporal smoothing reduces emotion jitter
- Efficient video streaming with MJPEG
- Background processing for non-blocking operation

---

**Built with ❤️ for better learning outcomes**
