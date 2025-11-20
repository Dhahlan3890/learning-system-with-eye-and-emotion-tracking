import cv2
import time
import joblib
import asyncio
import numpy as np
import json
import uuid
import random
from datetime import datetime, timedelta
from collections import deque, Counter
from typing import Deque, Optional, Dict, List
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, BackgroundTasks
from fastapi.responses import StreamingResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import mediapipe as mp
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch

# Import your existing emotion recognition modules
from live_emotion_inference import compute_features, vectorize_features

mp_face_mesh = mp.solutions.face_mesh

# -----------------------------
# Configuration
# -----------------------------
import os
MODEL_PATH = os.getenv("MODEL_PATH", "emotion_model.joblib")
LABELS_PATH = os.getenv("LABELS_PATH", "label_encoder.joblib")
CAM_INDEX = int(os.getenv("CAM_INDEX", "0"))
SMOOTH_WINDOW = int(os.getenv("SMOOTH_WINDOW", "10"))
GAZE_CHECK_INTERVAL = int(os.getenv("GAZE_CHECK_INTERVAL", "8"))  # minutes
FOCUS_ALERT_THRESHOLD = int(os.getenv("FOCUS_ALERT_THRESHOLD", "8"))  # minutes

# Load model + encoder
try:
    model = joblib.load(MODEL_PATH)
    le = joblib.load(LABELS_PATH)
    print(f"✅ Loaded emotion model from {MODEL_PATH}")
    print(f"✅ Loaded label encoder from {LABELS_PATH}")
except FileNotFoundError as e:
    print(f"⚠️  Warning: Model files not found: {e}")
    print("   Using demo mode with random emotions")
    model = None
    le = None
except Exception as e:
    print(f"⚠️  Warning: Could not load model files: {e}")
    print("   This might be due to NumPy version compatibility issues")
    print("   Using demo mode with random emotions")
    print("   To fix: Delete existing model files and let the system create new ones")
    model = None
    le = None

# Global state
recent: Deque[str] = deque(maxlen=SMOOTH_WINDOW)
active_sessions: Dict[str, Dict] = {}
connected_clients: List[WebSocket] = []
emotion_processing_active = False

app = FastAPI(
    title="Real-Time Learner Feedback System API",
    description="AI-powered learning analytics with facial emotion recognition and gaze tracking",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------
# Pydantic Models
# -----------------------------
class SessionStart(BaseModel):
    learner_name: str

class SessionEnd(BaseModel):
    session_id: str
    notes: Optional[str] = ""

class GazeData(BaseModel):
    session_id: str
    focused: bool
    timestamp: datetime

class EmotionData(BaseModel):
    emotion: str
    confidence: float
    timestamp: datetime

# -----------------------------
# Session Management
# -----------------------------
def create_session(learner_name: str) -> str:
    session_id = str(uuid.uuid4())
    session_data = {
        "id": session_id,
        "learner_name": learner_name,
        "start_time": datetime.now(),
        "end_time": None,
        "engagement": {"active": 0, "passive": 0, "distracted": 0},
        "gaze_tracking": {"focused": 0, "unfocused": 0},
        "emotions": [],
        "notes": "",
        "duration": 0,
        "last_gaze_check": datetime.now(),
        "focus_alerts": 0
    }
    active_sessions[session_id] = session_data
    return session_id

def end_session(session_id: str, notes: str = "") -> Dict:
    if session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = active_sessions[session_id]
    session["end_time"] = datetime.now()
    session["notes"] = notes
    session["duration"] = int((session["end_time"] - session["start_time"]).total_seconds() / 60)
    
    # Remove from active sessions
    completed_session = active_sessions.pop(session_id)
    return completed_session

def update_engagement(session_id: str, emotion: str):
    if session_id not in active_sessions:
        return
    
    # Map emotions to engagement levels
    emotion_map = {
        'happy': 'active',
        'neutral': 'passive',
        'sad': 'distracted',
        'angry': 'distracted',
        'fearful': 'distracted',
        'surprised': 'passive',
        'disgusted': 'distracted',
        # Handle any unexpected emotions
        # 'excited': 'active',
        # 'focused': 'active',
        # 'calm': 'passive'
    }
    
    level = emotion_map.get(emotion.lower(), 'passive')
    active_sessions[session_id]["engagement"][level] += 1
    active_sessions[session_id]["emotions"].append({
        "emotion": emotion,
        "timestamp": datetime.now()
    })

def update_gaze_tracking(session_id: str, focused: bool):
    if session_id not in active_sessions:
        return
    
    session = active_sessions[session_id]
    if focused:
        session["gaze_tracking"]["focused"] += 1
    else:
        session["gaze_tracking"]["unfocused"] += 1
    
    # Check if focus alert should be triggered
    now = datetime.now()
    time_since_last_check = (now - session["last_gaze_check"]).total_seconds() / 60
    
    if time_since_last_check >= FOCUS_ALERT_THRESHOLD and not focused:
        session["focus_alerts"] += 1
        session["last_gaze_check"] = now
        return True  # Alert should be shown
    
    return False

# -----------------------------
# Background emotion processing
# -----------------------------
async def process_emotions_continuously():
    """Continuously process video frames for emotion detection."""
    global emotion_processing_active
    emotion_processing_active = True
    
    cap = cv2.VideoCapture(CAM_INDEX)
    if not cap.isOpened():
        print("❌ Cannot open camera for emotion processing")
        emotion_processing_active = False
        return

    with mp_face_mesh.FaceMesh(
        static_image_mode=False,
        max_num_faces=1,
        refine_landmarks=False,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5
    ) as face_mesh:
        
        while emotion_processing_active and connected_clients:
            try:
                ok, frame = cap.read()
                if not ok:
                    continue

                h, w = frame.shape[:2]
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                result = face_mesh.process(rgb)

                pred_label: Optional[str] = None
                conf: Optional[float] = None

                if result.multi_face_landmarks:
                    fl = result.multi_face_landmarks[0]
                    landmarks = []
                    for lm in fl.landmark:
                        x_px = int(round(lm.x * w))
                        y_px = int(round(lm.y * h))
                        z_px = lm.z * w
                        landmarks.append((x_px, y_px, z_px))

                    if model and le:
                        try:
                            feats = compute_features(landmarks, w, h)
                            X = vectorize_features(feats)
                            y_pred = model.predict(X)[0]
                            pred_label = le.inverse_transform([y_pred])[0]
                            if hasattr(model, "predict_proba"):
                                proba = model.predict_proba(X)[0]
                                conf = float(np.max(proba))
                        except Exception as e:
                            pred_label = None
                            print(f"Emotion prediction error: {e}")
                    else:
                        # Demo emotions for development
                        demo_emotions = ['happy', 'sad', 'angry', 'fearful', 'surprised', 'disgusted', 'neutral']
                        pred_label = np.random.choice(demo_emotions)
                        conf = np.random.uniform(0.6, 0.95)

                # Add to recent emotions for temporal smoothing
                if pred_label and not pred_label.startswith("ERR"):
                    recent.append(pred_label)

                # Send emotion to all connected clients
                if recent and connected_clients:
                    most_common, _ = Counter(recent).most_common(1)[0]
                    emotion_message = {
                        "type": "emotion",
                        "emotion": most_common,
                        "confidence": conf,
                        "timestamp": datetime.now().isoformat()
                    }
                    
                    # Send to all connected WebSocket clients
                    disconnected_clients = []
                    for client in connected_clients:
                        try:
                            await client.send_json(emotion_message)
                        except Exception:
                            disconnected_clients.append(client)
                    
                    # Remove disconnected clients
                    for client in disconnected_clients:
                        if client in connected_clients:
                            connected_clients.remove(client)

                # Sleep to control processing rate
                await asyncio.sleep(0.1)  # Process at ~10 FPS
                
            except Exception as e:
                print(f"Error in emotion processing: {e}")
                await asyncio.sleep(0.5)
    
    cap.release()
    emotion_processing_active = False

# -----------------------------
# Frame generator for MJPEG stream (legacy endpoint)
# -----------------------------
def frame_generator():
    cap = cv2.VideoCapture(CAM_INDEX)
    if not cap.isOpened():
        raise RuntimeError("❌ Cannot open camera")

    with mp_face_mesh.FaceMesh(
        static_image_mode=False,
        max_num_faces=1,
        refine_landmarks=False,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5
    ) as face_mesh:
        prev_t = time.time()
        while True:
            ok, frame = cap.read()
            if not ok:
                break

            h, w = frame.shape[:2]
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            result = face_mesh.process(rgb)

            pred_label: Optional[str] = None
            conf: Optional[float] = None

            if result.multi_face_landmarks:
                fl = result.multi_face_landmarks[0]
                # Convert landmarks to the format expected by your compute_features function
                landmarks = []
                for lm in fl.landmark:
                    x_px = int(round(lm.x * w))
                    y_px = int(round(lm.y * h))
                    z_px = lm.z * w
                    landmarks.append((x_px, y_px, z_px))

                if model and le:
                    try:
                        feats = compute_features(landmarks, w, h)
                        X = vectorize_features(feats)
                        y_pred = model.predict(X)[0]
                        pred_label = le.inverse_transform([y_pred])[0]
                        if hasattr(model, "predict_proba"):
                            proba = model.predict_proba(X)[0]
                            conf = float(np.max(proba))
                    except Exception as e:
                        pred_label = f"ERR: {e}"
                        print(f"Emotion prediction error: {e}")
                else:
                    # Demo emotions for development
                    demo_emotions = ['happy', 'sad', 'angry', 'fearful', 'surprised', 'disgusted', 'neutral']
                    pred_label = np.random.choice(demo_emotions)
                    conf = np.random.uniform(0.6, 0.95)

            # Temporal smoothing
            if pred_label and not pred_label.startswith("ERR"):
                recent.append(pred_label)
                most_common, _ = Counter(recent).most_common(1)[0]
                smoothed_label = most_common
            else:
                smoothed_label = None

            # FPS
            now = time.time()
            fps = 1.0 / (now - prev_t) if now > prev_t else 0.0
            prev_t = now

            # Draw overlays
            overlay = frame.copy()
            y0 = 30
            cv2.putText(overlay, f"FPS: {fps:.1f}", (10, y0),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255,255,255), 2)
            y0 += 25

            if smoothed_label:
                txt = f"Emotion: {smoothed_label}"
                if conf is not None:
                    txt += f" ({conf:.2f})"
                cv2.putText(overlay, txt, (10, y0),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,255,0), 2)
            elif pred_label:
                cv2.putText(overlay, f"Prediction: {pred_label}", (10, y0),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,255,255), 2)
            else:
                cv2.putText(overlay, "No face detected", (10, y0),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,0,255), 2)

            # Encode JPEG
            ret, jpeg = cv2.imencode('.jpg', overlay)
            if not ret:
                continue

            # Stream as multipart/x-mixed-replace
            yield (b"--frame\r\n"
                   b"Content-Type: image/jpeg\r\n\r\n" + jpeg.tobytes() + b"\r\n")

# -----------------------------
# PDF Report Generation
# -----------------------------
def generate_pdf_report(session_data: Dict) -> str:
    filename = f"session_report_{session_data['id']}.pdf"
    doc = SimpleDocTemplate(filename, pagesize=letter)
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        spaceAfter=30,
        alignment=1  # Center
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        spaceAfter=12,
        textColor=colors.darkblue
    )
    
    # Build content
    story = []
    
    # Title
    story.append(Paragraph("Learning Session Report", title_style))
    story.append(Spacer(1, 20))
    
    # Session Info
    story.append(Paragraph("Session Information", heading_style))
    session_info = [
        ["Learner Name:", session_data["learner_name"]],
        ["Session ID:", session_data["id"]],
        ["Start Time:", session_data["start_time"].strftime("%Y-%m-%d %H:%M:%S")],
        ["End Time:", session_data["end_time"].strftime("%Y-%m-%d %H:%M:%S") if session_data["end_time"] else "N/A"],
        ["Duration:", f"{session_data['duration']} minutes"]
    ]
    
    session_table = Table(session_info, colWidths=[2*inch, 4*inch])
    session_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('BACKGROUND', (1, 0), (1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    story.append(session_table)
    story.append(Spacer(1, 20))
    
    # Engagement Analysis
    story.append(Paragraph("Engagement Analysis", heading_style))
    engagement = session_data["engagement"]
    total_engagement = sum(engagement.values())
    
    if total_engagement > 0:
        active_pct = (engagement["active"] / total_engagement) * 100
        passive_pct = (engagement["passive"] / total_engagement) * 100
        distracted_pct = (engagement["distracted"] / total_engagement) * 100
        
        engagement_data = [
            ["Engagement Level", "Minutes", "Percentage"],
            ["Active (Fully Engaged)", str(engagement["active"]), f"{active_pct:.1f}%"],
            ["Passive (Partially Engaged)", str(engagement["passive"]), f"{passive_pct:.1f}%"],
            ["Distracted (Not Focused)", str(engagement["distracted"]), f"{distracted_pct:.1f}%"]
        ]
    else:
        engagement_data = [
            ["Engagement Level", "Minutes", "Percentage"],
            ["Active (Fully Engaged)", "0", "0%"],
            ["Passive (Partially Engaged)", "0", "0%"],
            ["Distracted (Not Focused)", "0", "0%"]
        ]
    
    engagement_table = Table(engagement_data, colWidths=[2.5*inch, 1.5*inch, 1.5*inch])
    engagement_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    story.append(engagement_table)
    story.append(Spacer(1, 20))
    
    # Gaze Tracking Results
    story.append(Paragraph("Gaze Tracking Results", heading_style))
    gaze = session_data["gaze_tracking"]
    total_gaze = gaze["focused"] + gaze["unfocused"]
    focus_score = (gaze["focused"] / total_gaze * 100) if total_gaze > 0 else 0
    
    gaze_data = [
        ["Metric", "Count", "Percentage"],
        ["Focused", str(gaze["focused"]), f"{focus_score:.1f}%"],
        ["Unfocused", str(gaze["unfocused"]), f"{100-focus_score:.1f}%"],
        ["Focus Alerts", str(session_data["focus_alerts"]), "N/A"]
    ]
    
    gaze_table = Table(gaze_data, colWidths=[2.5*inch, 1.5*inch, 1.5*inch])
    gaze_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.darkgreen),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.lightgreen),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    story.append(gaze_table)
    story.append(Spacer(1, 20))
    
    # Notes
    if session_data.get("notes"):
        story.append(Paragraph("Session Notes", heading_style))
        story.append(Paragraph(session_data["notes"], styles['Normal']))
        story.append(Spacer(1, 20))
    
    # Summary
    story.append(Paragraph("Summary", heading_style))
    summary_text = f"""
    This session lasted {session_data['duration']} minutes with an overall engagement level of {active_pct:.1f}% active engagement.
    The learner showed {focus_score:.1f}% focus during gaze tracking checks, with {session_data['focus_alerts']} focus alerts triggered.
    """
    story.append(Paragraph(summary_text, styles['Normal']))
    
    # Build PDF
    doc.build(story)
    return filename

# -----------------------------
# API Routes
# -----------------------------
@app.get("/")
async def root():
    return {
        "status": "running", 
        "msg": "Real-Time Learner Feedback System API",
        "version": "1.0.0"
    }

@app.get("/video_feed")
async def video_feed():
    """MJPEG streaming endpoint."""
    return StreamingResponse(frame_generator(),
                             media_type="multipart/x-mixed-replace; boundary=frame")

@app.post("/sessions/start")
async def start_session(session_data: SessionStart):
    """Start a new learning session."""
    session_id = create_session(session_data.learner_name)
    return {"session_id": session_id, "message": "Session started successfully"}

@app.post("/sessions/end")
async def end_session_endpoint(session_data: SessionEnd):
    """End a learning session."""
    try:
        completed_session = end_session(session_data.session_id, session_data.notes)
        return {"message": "Session ended successfully", "session": completed_session}
    except HTTPException as e:
        raise e

@app.get("/sessions/{session_id}")
async def get_session(session_id: str):
    """Get session data."""
    if session_id in active_sessions:
        return active_sessions[session_id]
    else:
        raise HTTPException(status_code=404, detail="Session not found")

@app.get("/sessions/{session_id}/report")
async def generate_session_report(session_id: str, background_tasks: BackgroundTasks):
    """Generate PDF report for a session."""
    if session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session_data = active_sessions[session_id]
    filename = generate_pdf_report(session_data)
    
    return FileResponse(
        filename, 
        media_type='application/pdf',
        filename=f"learning_report_{session_data['learner_name']}_{datetime.now().strftime('%Y%m%d')}.pdf"
    )

@app.post("/sessions/{session_id}/gaze")
async def update_gaze(session_id: str, gaze_data: GazeData):
    """Update gaze tracking data."""
    alert_triggered = update_gaze_tracking(session_id, gaze_data.focused)
    return {"message": "Gaze data updated", "alert_triggered": alert_triggered}

@app.post("/sessions/{session_id}/emotion")
async def update_emotion(session_id: str, emotion_data: EmotionData):
    """Update emotion data."""
    update_engagement(session_id, emotion_data.emotion)
    return {"message": "Emotion data updated"}

@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    """WebSocket for real-time emotion and gaze data."""
    global emotion_processing_active
    await ws.accept()
    connected_clients.append(ws)
    
    # Start emotion processing if not already running
    if not emotion_processing_active:
        asyncio.create_task(process_emotions_continuously())
    
    try:
        while True:
            # Check for focus alerts in active sessions
            for session_id, session in active_sessions.items():
                now = datetime.now()
                time_since_last_check = (now - session["last_gaze_check"]).total_seconds() / 60
                
                if time_since_last_check >= FOCUS_ALERT_THRESHOLD:
                    await ws.send_json({
                        "type": "focus_alert",
                        "session_id": session_id,
                        "message": "You are losing focus",
                        "timestamp": now.isoformat()
                    })
                    session["last_gaze_check"] = now
            
            await asyncio.sleep(1)  # Check for alerts every second
            
    except WebSocketDisconnect:
        if ws in connected_clients:
            connected_clients.remove(ws)
        # Stop emotion processing if no clients connected
        if not connected_clients:
            emotion_processing_active = False
    except Exception as e:
        print(f"WebSocket error: {e}")
        if ws in connected_clients:
            connected_clients.remove(ws)
        # Stop emotion processing if no clients connected
        if not connected_clients:
            emotion_processing_active = False

@app.websocket("/ws/{session_id}")
async def session_websocket(ws: WebSocket, session_id: str):
    """WebSocket for specific session data."""
    await ws.accept()
    
    try:
        while True:
            if session_id in active_sessions:
                session = active_sessions[session_id]
                await ws.send_json({
                    "type": "session_update",
                    "session_id": session_id,
                    "engagement": session["engagement"],
                    "gaze_tracking": session["gaze_tracking"],
                    "focus_alerts": session["focus_alerts"],
                    "timestamp": datetime.now().isoformat()
                })
            
            await asyncio.sleep(1)  # Update every second
            
    except WebSocketDisconnect:
        pass
    except Exception as e:
        print(f"Session WebSocket error: {e}")

# -----------------------------
# Teacher Endpoints
# -----------------------------
class CreateSessionRequest(BaseModel):
    teacher_name: str
    subject: str
    max_students: int = 30

live_sessions: Dict[str, Dict] = {}  # Store active live sessions with students

@app.post("/teacher/sessions/create")
async def create_live_session(request: CreateSessionRequest):
    """Teacher creates a new live session."""
    session_id = str(uuid.uuid4())
    session_code = ''.join(random.choices('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', k=6))
    
    live_sessions[session_id] = {
        "id": session_id,
        "session_code": session_code,
        "teacher_name": request.teacher_name,
        "subject": request.subject,
        "start_time": datetime.now(),
        "end_time": None,
        "max_students": request.max_students,
        "students": {},  # studentId -> student data
        "is_active": True
    }
    
    return {
        "session_id": session_id,
        "session_code": session_code,
        "message": "Session created successfully"
    }

@app.post("/teacher/sessions/{session_id}/end")
async def end_live_session(session_id: str):
    """Teacher ends a live session."""
    if session_id not in live_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    live_sessions[session_id]["end_time"] = datetime.now()
    live_sessions[session_id]["is_active"] = False
    
    # Calculate duration
    duration = (live_sessions[session_id]["end_time"] - live_sessions[session_id]["start_time"]).total_seconds() / 60
    live_sessions[session_id]["duration"] = int(duration)
    
    return {"message": "Session ended successfully", "duration": duration}

@app.get("/teacher/sessions/{session_id}/report")
async def get_session_report(session_id: str):
    """Generate and download session report for teacher."""
    if session_id not in live_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = live_sessions[session_id]
    
    # Generate PDF report
    filename = f"session_{session_id}_report.pdf"
    doc = SimpleDocTemplate(filename, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    # Title
    title_style = ParagraphStyle('CustomTitle', parent=styles['Heading1'], fontSize=18, spaceAfter=30, alignment=1)
    story.append(Paragraph(f"Session Report: {session['subject']}", title_style))
    story.append(Spacer(1, 20))
    
    # Session Info
    session_info = [
        ["Teacher:", session["teacher_name"]],
        ["Subject:", session["subject"]],
        ["Session Code:", session["session_code"]],
        ["Start Time:", session["start_time"].strftime("%Y-%m-%d %H:%M:%S")],
        ["Total Students:", str(len(session["students"]))]
    ]
    
    session_table = Table(session_info, colWidths=[2*inch, 4*inch])
    session_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    story.append(session_table)
    story.append(Spacer(1, 20))
    
    # Student Summary
    if session["students"]:
        story.append(Paragraph("Student Performance Summary", styles['Heading2']))
        student_data = [["Student Name", "Avg. Engagement", "Focus Level", "Alerts"]]
        
        for student_name, student_info in session["students"].items():
            avg_engagement = student_info.get("engagement", "N/A")
            focus_level = student_info.get("focus_level", 0)
            alerts = student_info.get("alerts", 0)
            student_data.append([student_name, avg_engagement, f"{focus_level}%", str(alerts)])
        
        student_table = Table(student_data, colWidths=[2*inch, 1.5*inch, 1.5*inch, 1*inch])
        student_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(student_table)
    
    doc.build(story)
    return FileResponse(filename, filename=filename, media_type='application/pdf')

@app.get("/teacher/sessions/{session_id}/students/{student_name}/report")
async def get_student_report(session_id: str, student_name: str):
    """Generate individual student report."""
    if session_id not in live_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = live_sessions[session_id]
    if student_name not in session["students"]:
        raise HTTPException(status_code=404, detail="Student not found in session")
    
    student = session["students"][student_name]
    
    # Generate PDF report for student
    filename = f"student_{student_name}_{session_id}_report.pdf"
    doc = SimpleDocTemplate(filename, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    # Title
    title_style = ParagraphStyle('CustomTitle', parent=styles['Heading1'], fontSize=18, spaceAfter=30, alignment=1)
    story.append(Paragraph(f"Student Report: {student_name}", title_style))
    story.append(Spacer(1, 20))
    
    # Student Details
    student_info = [
        ["Student Name:", student_name],
        ["Session:", session["subject"]],
        ["Teacher:", session["teacher_name"]],
        ["Engagement:", student.get("engagement", "N/A")],
        ["Focus Level:", f"{student.get('focus_level', 0)}%"],
        ["Alerts Triggered:", str(student.get("alerts", 0))]
    ]
    
    student_table = Table(student_info, colWidths=[2*inch, 4*inch])
    student_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    story.append(student_table)
    
    doc.build(story)
    return FileResponse(filename, filename=filename, media_type='application/pdf')

# -----------------------------
# Student Endpoints
# -----------------------------
class JoinSessionRequest(BaseModel):
    session_code: str
    student_name: str

class StudentUpdateRequest(BaseModel):
    student_name: str
    emotion: str
    engagement: str
    focus_level: int

@app.post("/student/sessions/join")
async def join_session(request: JoinSessionRequest):
    """Student joins a live session using session code."""
    # Find session by code
    session_id = None
    for sid, session in live_sessions.items():
        if session["session_code"] == request.session_code and session["is_active"]:
            session_id = sid
            break
    
    if not session_id:
        raise HTTPException(status_code=404, detail="Session not found or inactive")
    
    session = live_sessions[session_id]
    
    # Check if session is full
    if len(session["students"]) >= session["max_students"]:
        raise HTTPException(status_code=400, detail="Session is full")
    
    # Add student to session
    session["students"][request.student_name] = {
        "name": request.student_name,
        "joined_at": datetime.now(),
        "emotion": "neutral",
        "engagement": "active",
        "focus_level": 100,
        "alerts": 0
    }
    
    return {
        "session_id": session_id,
        "teacher_name": session["teacher_name"],
        "subject": session["subject"],
        "start_time": session["start_time"].isoformat(),
        "message": "Joined session successfully"
    }

@app.post("/student/sessions/{session_id}/update")
async def update_student_stats(session_id: str, request: StudentUpdateRequest):
    """Update student's real-time stats."""
    if session_id not in live_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = live_sessions[session_id]
    if request.student_name not in session["students"]:
        raise HTTPException(status_code=404, detail="Student not in session")
    
    # Update student data
    student = session["students"][request.student_name]
    student["emotion"] = request.emotion
    student["engagement"] = request.engagement
    student["focus_level"] = request.focus_level
    
    # Check for focus alert
    if request.focus_level < 40:
        student["alerts"] = student.get("alerts", 0) + 1
    
    return {"message": "Stats updated successfully"}

@app.post("/student/sessions/{session_id}/leave")
async def leave_session(session_id: str, request: dict):
    """Student leaves a session."""
    if session_id not in live_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    student_name = request.get("student_name")
    session = live_sessions[session_id]
    
    if student_name in session["students"]:
        del session["students"][student_name]
    
    return {"message": "Left session successfully"}

if __name__ == "__main__":
    import uvicorn
    import random  # Add this import for session code generation
    uvicorn.run(app, host="0.0.0.0", port=8000)
