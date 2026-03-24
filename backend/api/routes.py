from fastapi import APIRouter, BackgroundTasks, HTTPException
from typing import Dict, Any, List
from pydantic import BaseModel
from datetime import datetime
import uuid

# Define the router
router = APIRouter(prefix="/api/v1")

# Stable API Contract Schema
class TrafficInferenceResponse(BaseModel):
    density: float
    disturbances: List[str]
    signal: str
    reason: str
    stress: float

class TelemetryData(BaseModel):
    frame_id: str
    timestamp: datetime
    data: TrafficInferenceResponse

# Mock active inference state for now
# This will later be replaced by the InferenceManager
active_inferences: Dict[str, Any] = {}

def process_inference_task(inference_id: str):
    """
    Decoupled background task for inference.
    In real implementation, this calls YOLO + ByteTrack.
    """
    # Placeholder for Task 3 implementation
    pass

@router.post("/inference", response_model=TrafficInferenceResponse)
async def create_inference(background_tasks: BackgroundTasks):
    """
    Trigger a new inference cycle.
    Decouples the heavy lifting using BackgroundTasks.
    """
    inference_id = str(uuid.uuid4())
    
    # Decouple the inference thread
    background_tasks.add_task(process_inference_task, inference_id)
    
    # Return the stable contract (Initial mock/status)
    return TrafficInferenceResponse(
        density=0.45,
        disturbances=["None"],
        signal="Green",
        reason="Optimal flow detected",
        stress=0.1
    )

@router.get("/telemetry", response_model=List[TelemetryData])
async def get_telemetry():
    """
    Fetch historical telemetry logs (from Supabase in production).
    """
    # Placeholder for actual Supabase integration
    return []

@router.post("/telemetry")
async def log_telemetry(data: TelemetryData):
    """
    Log a specific frame's inference data.
    """
    # Placeholder for actual Supabase insert
    return {"status": "success", "logged_at": datetime.now()}
