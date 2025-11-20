"""
Demo data generator for testing the system without actual emotion recognition model
"""

import random
import time
from datetime import datetime, timedelta
from typing import List, Dict

# Demo emotions and their engagement levels
DEMO_EMOTIONS = {
    'happy': 'active',
    'excited': 'active', 
    'focused': 'active',
    'neutral': 'passive',
    'calm': 'passive',
    'sad': 'distracted',
    'angry': 'distracted',
    'fearful': 'distracted',
    'surprised': 'passive'
}

def generate_demo_emotion() -> str:
    """Generate a random emotion for demo purposes."""
    return random.choice(list(DEMO_EMOTIONS.keys()))

def generate_demo_session_data(duration_minutes: int = 30) -> Dict:
    """Generate demo session data for testing."""
    start_time = datetime.now() - timedelta(minutes=duration_minutes)
    end_time = datetime.now()
    
    # Generate engagement data
    total_minutes = duration_minutes
    active_minutes = random.randint(int(total_minutes * 0.4), int(total_minutes * 0.7))
    passive_minutes = random.randint(int(total_minutes * 0.2), int(total_minutes * 0.4))
    distracted_minutes = total_minutes - active_minutes - passive_minutes
    
    # Generate gaze tracking data
    gaze_checks = duration_minutes // 8  # Check every 8 minutes
    focused_checks = random.randint(int(gaze_checks * 0.6), gaze_checks)
    unfocused_checks = gaze_checks - focused_checks
    
    return {
        "id": f"demo_session_{int(time.time())}",
        "learner_name": "Demo Learner",
        "start_time": start_time,
        "end_time": end_time,
        "engagement": {
            "active": active_minutes,
            "passive": passive_minutes,
            "distracted": distracted_minutes
        },
        "gaze_tracking": {
            "focused": focused_checks,
            "unfocused": unfocused_checks
        },
        "emotions": generate_emotion_timeline(duration_minutes),
        "notes": "This is a demo session with generated data for testing purposes.",
        "duration": duration_minutes,
        "focus_alerts": random.randint(0, 3)
    }

def generate_emotion_timeline(duration_minutes: int) -> List[Dict]:
    """Generate a timeline of emotions for the session."""
    emotions = []
    current_time = datetime.now() - timedelta(minutes=duration_minutes)
    
    for i in range(duration_minutes):
        emotion = generate_demo_emotion()
        emotions.append({
            "emotion": emotion,
            "timestamp": current_time + timedelta(minutes=i)
        })
    
    return emotions

def generate_demo_sessions(count: int = 5) -> List[Dict]:
    """Generate multiple demo sessions."""
    sessions = []
    for i in range(count):
        duration = random.randint(15, 60)  # 15-60 minutes
        session = generate_demo_session_data(duration)
        sessions.append(session)
    
    return sessions

if __name__ == "__main__":
    # Generate demo data for testing
    demo_sessions = generate_demo_sessions(3)
    
    print("Demo Sessions Generated:")
    for session in demo_sessions:
        print(f"\nSession: {session['learner_name']}")
        print(f"Duration: {session['duration']} minutes")
        print(f"Engagement: {session['engagement']}")
        print(f"Focus Score: {(session['gaze_tracking']['focused'] / (session['gaze_tracking']['focused'] + session['gaze_tracking']['unfocused']) * 100):.1f}%")
