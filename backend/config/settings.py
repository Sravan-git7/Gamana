"""
Central configuration settings for the Gamana backend.
Defines all thresholds, weights, and tuning parameters.
Implementation follows a singleton pattern via get_settings().
"""

from dataclasses import dataclass, field
from typing import Dict, List

@dataclass
class Settings:
    """
    Central settings for the Gamana inference engine and API.
    All tuning parameters and thresholds are defined here to avoid magic numbers.
    """
    
    # A. Video Settings
    frame_width: int = 1280
    """Expected width of the input video frame."""
    frame_height: int = 720
    """Expected height of the input video frame."""
    fps: float = 30.0
    """Expected frames per second of the input video."""
    
    # B. Detection Settings
    confidence_threshold: float = 0.5
    """Minimum confidence score for YOLOv8 detection to be valid."""
    valid_classes: List[int] = field(default_factory=lambda: [2, 3, 5, 7])
    """COCO class IDs for vehicles to detect (e.g., cars, motorcycles, bus, truck)."""
    
    # C. Tracking Settings
    max_distance_threshold: float = 30.0
    """Maximum spatial distance to associate tracklets in ByteTrack."""
    max_grace_frames: int = 30
    """Number of frames to keep an ID alive after losing detection."""
    
    # D. Feature Settings
    speed_stop_threshold: float = 0.1
    """Normalized speed below which a vehicle is considered stopped."""
    speed_slow_threshold: float = 0.3
    """Normalized speed below which a vehicle is considered slow-moving."""
    
    # E. Disturbance Settings
    phantom_speed_drop_threshold: float = 0.4
    """Magnitude of speed drop required to trigger a phantom braking event."""
    phantom_variance_threshold: float = 0.2
    """Threshold for speed variance across vehicles indicating disturbances."""
    imbalance_threshold: float = 0.6
    """Threshold for detecting lane imbalance."""
    queue_growth_threshold: float = 2.0
    """Threshold for continuous queue growth rate (vehicles/sec)."""
    
    # F. Normalization Settings
    sigmoid_k: float = 0.5
    """Steepness parameter for sigmoid normalization functions."""
    sigmoid_midpoint: float = 10.0
    """Midpoint parameter for sigmoid normalization functions."""
    
    # G. Decision Settings
    min_green_time: int = 15
    """Minimum green light duration in seconds."""
    max_green_time: int = 60
    """Maximum green light duration in seconds."""
    pressure_weights: Dict[str, float] = field(default_factory=lambda: {"queue": 1.0, "wait_time": 0.5})
    """Weights for the traffic pressure calculation."""
    
    alpha: float = 0.3
    """Weight for vehicle density in pressure calculation."""
    beta: float = 0.4
    """Weight for queue length in pressure calculation."""
    gamma: float = 0.3
    """Weight for multi-factor disturbances in pressure calculation."""
    disturbance_weights: Dict[str, float] = field(default_factory=lambda: {
        "phantom_braking": 0.3,
        "queue_build_up": 0.3,
        "stop_go": 0.2,
        "imbalance": 0.2
    })
    """Relative weights of specific disturbances."""
    
    # H. System Settings
    warmup_frames: int = 10
    """Number of frames to skip before beginning metric calculations."""
    smoothing_alpha: float = 0.7
    """Exponential smoothing factor (alpha) for metrics."""

# Singleton instance
_settings_instance = None

def get_settings() -> Settings:
    """
    Retrieve the singleton instance of the Settings class.
    
    Returns:
        Settings: The active settings configuration.
    """
    global _settings_instance
    if _settings_instance is None:
        _settings_instance = Settings()
    return _settings_instance
