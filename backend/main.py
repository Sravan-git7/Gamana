"""
Gamana Backend Master API.
Orchestrates the entire CV and mathematical pipeline into a simple HTTP API.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Import all core modules
from backend.modules.video_stream import VideoStream
from backend.modules.detector import Detector
from backend.modules.tracker import Tracker
from backend.modules.feature_engine import FeatureEngine
from backend.modules.behavior_engine import BehaviorEngine
from backend.modules.decision_engine import DecisionEngine

# Initialize FastAPI app
app = FastAPI(title="Gamana Core Backend")

# Frontend CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components globally (loads models and settings into memory once)
video = VideoStream(0)
detector = Detector()
tracker = Tracker()
features = FeatureEngine()
behavior = BehaviorEngine()
decision = DecisionEngine()

@app.get("/")
def root():
    """Health check endpoint."""
    return {"status": "Gamana backend running"}

@app.get("/traffic")
def get_traffic():
    """
    Main pipeline loop execution for a single frame.
    Calculates everything sequentially and returns the JSON payload.
    """
    # A. Read frame
    ok, frame, dt = video.read()
    if not ok:
        return {"error": "video not available"}
        
    # B. Detection (YOLOv8)
    detections = detector.detect(frame)
    
    # C. Tracking (Euclidean Euclidean Distance ID assignment)
    tracked = tracker.update(detections)
    
    # D. Feature extraction (Velocities, Aggregates)
    feature_data = features.update(tracked, dt)
    
    # E. Behavior detection (Phantom Braking, Stop & Go)
    behavior_data = behavior.detect(feature_data)
    
    # F. Prepare lane input (Hackathon simplification to 1 main lane)
    lanes_data = [
        {
            "id": "lane_1",
            "density": feature_data.get("density", 0.0),
            "queue": feature_data.get("queue", 0.0),
            "disturbances": behavior_data
        }
    ]
    
    # G. Decision Engine (Algorithmic Pressure Calculation)
    result = decision.compute(lanes_data)
    
    # H. Return comprehensive payload
    return {
        "features": feature_data,
        "behaviors": behavior_data,
        "decision": result
    }
