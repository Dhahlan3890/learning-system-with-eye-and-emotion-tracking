# 🎓 Real-Time Learning Analytics System - Demo Mode

## 🚀 Quick Start Guide

### Running in Demo Mode (No Backend Required)

The application now runs in **DEMO MODE** by default, allowing you to test all features without setting up the backend!

### 📝 How to Test

1. **Start the Frontend**
   ```bash
   npm run dev
   ```

2. **Open Browser**
   ```
   http://localhost:3000
   ```

## 👨‍🏫 Testing as Teacher

1. Click **"I'm a Teacher"**
2. Enter your name (e.g., "Prof. Smith")
3. Click **"Create New Session"**
4. Enter a subject (e.g., "Mathematics")
5. Click **"Create Session"**

### What You'll See:
- ✅ **6-digit session code** (automatically generated)
- ✅ **Mock students** join automatically (Alice, Bob, Carol, etc.)
- ✅ **Real-time updates** - student emotions and engagement change every 3 seconds
- ✅ **Live statistics** - engagement averages, focus levels, alerts
- ✅ **Student monitoring** - see individual student metrics
- ✅ **Download reports** - simulated PDF generation

### Features to Test:
- 📋 **Copy session code** - click to copy to clipboard
- 📊 **View statistics** - monitor class engagement
- 👥 **Student overview** - check individual performance
- 📥 **Download reports** - session and student reports
- ⏹️ **End session** - stop monitoring and review past sessions

## 👨‍🎓 Testing as Student

1. Click **"I'm a Student"**
2. Enter your name (e.g., "John Doe")
3. Enter **ANY 6-digit code** (e.g., "ABC123")
4. Click **"Join Session"**

### What You'll See:
- ✅ **Mock session** - connected to "Prof. Anderson's Advanced Mathematics"
- ✅ **Live video feed** - your camera with emotion detection
- ✅ **Real-time feedback** - engagement level updates
- ✅ **Focus tracking** - personal performance metrics
- ✅ **Engagement tips** - helpful learning suggestions

### Features to Test:
- 📹 **Video feed** - enable camera to see overlays
- 🎯 **Real-time emotion** - see detected emotions (mock data in demo)
- 📊 **Engagement analytics** - view your performance chart
- ⚠️ **Focus alerts** - receive attention reminders
- 🚪 **Leave session** - exit and return to join screen

## 🎨 Demo Mode Features

### Mock Data Includes:
- **Random session codes** (6 characters)
- **5 virtual students** with varying engagement levels
- **Auto-updating emotions** (happy, neutral, focused, surprised, calm)
- **Dynamic engagement** (active, passive, distracted)
- **Realistic focus levels** (60-100%)
- **Simulated real-time updates** (every 3 seconds)

### Visual Indicators:
- 🔵 **"DEMO MODE"** badge in header
- 🟢 **Live session** indicator with pulse animation
- 📊 **Real-time statistics** dashboard
- 🎯 **Engagement color coding**:
  - 🟢 Green = Active/Engaged
  - 🟡 Yellow = Passive
  - 🔴 Red = Distracted

## 🔧 Switching to Production Mode

To connect to the real backend:

1. **Start Backend**
   ```bash
   cd backend
   python main.py
   ```

2. **Update Components**
   In `TeacherDashboard.tsx` and `StudentDashboard.tsx`:
   ```typescript
   const [useMockData] = useState(false) // Change to false
   ```

3. **Restart Frontend**
   The app will now connect to `http://localhost:8000`

## 📱 Testing Workflow

### Complete Teacher-Student Flow:

1. **Open 2 Browser Windows** (or tabs)

2. **Window 1 - Teacher:**
   - Select Teacher role
   - Enter name: "Prof. Williams"
   - Create session: "Physics 101"
   - Note the **session code**

3. **Window 2 - Student:**
   - Select Student role
   - Enter name: "Sarah"
   - Join with any code
   - Allow camera access
   - See real-time feedback

4. **Back to Window 1:**
   - Watch students appear
   - Monitor engagement
   - View statistics
   - Download reports

5. **Test Session End:**
   - Teacher ends session
   - Review past sessions
   - Download final reports

## 🎯 Key Features to Demonstrate

### Teacher Dashboard:
- ✨ Session creation with custom subjects
- 🔑 Easy-to-share session codes
- 👥 Multi-student monitoring
- 📊 Real-time statistics dashboard
- 📥 Report generation
- 📈 Engagement analytics

### Student Dashboard:
- 🔐 Simple join process
- 📹 Live video monitoring
- 🎯 Personal engagement tracking
- ⚠️ Focus alerts
- 💡 Learning tips
- 📊 Performance feedback

## 🐛 Troubleshooting

### Issue: No students showing in teacher view
- **Solution:** They're randomly generated - refresh or wait 3 seconds for updates

### Issue: Can't join as student
- **Solution:** Enter ANY 6 digits in demo mode - all codes work!

### Issue: Camera not working
- **Solution:** Demo mode works without camera. For real camera, allow browser permissions

### Issue: Emotions not changing
- **Solution:** In demo mode, emotions update every 3 seconds automatically

## 📚 Next Steps

1. **Test all UI flows** - Navigate through teacher and student experiences
2. **Check responsiveness** - Test on different screen sizes
3. **Verify animations** - Ensure smooth transitions
4. **Test error states** - Try edge cases
5. **Review mock data** - Ensure realistic simulation

## 🎉 Demo Mode Benefits

- ✅ **No backend setup required**
- ✅ **Instant testing**
- ✅ **Safe environment**
- ✅ **Realistic simulation**
- ✅ **Easy demonstration**
- ✅ **Quick iterations**

---

**Happy Testing! 🚀**

For questions or issues, the demo mode provides realistic simulation of all features without requiring database or backend setup.
