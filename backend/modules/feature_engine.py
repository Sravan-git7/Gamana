"""
Feature Engine for Gamana.
Computes higher-order traffic features (density, speed arrays, variance, queues) 
from raw tracker bounding boxes and precise wall-clock delta times.
"""

import numpy as np
from collections import deque

from backend.utils.smoothing import RollingMedian, smooth_exponential
from backend.utils.normalization import normalize_vector
from backend.config.settings import get_settings

class FeatureEngine:
    """
    Calculates moving traffic parameters on a frame-by-frame basis.
    Maintains historical caches to calculate velocities sequentially.
    """
    def __init__(self):
        self.settings = get_settings()
        
        self.history = {}            # Dict[track_id, (cx, cy)]
        self.speed_history = {}      # Dict[track_id, RollingMedian instance]
        self.global_speed_window = deque(maxlen=10)
        self.global_avg_speed = 0.0

    def _get_center(self, bbox: tuple) -> tuple:
        """Calculate the absolute center coordinates from a bounding box."""
        x1, y1, x2, y2 = bbox
        return ((x1 + x2) / 2.0, (y1 + y2) / 2.0)

    def update(self, detections: list[dict], dt: float) -> dict:
        """
        Process a list of tracker detections through the feature mathematical engine.
        
        Args:
            detections: List of dictionaries requiring "id" and "bbox".
            dt: Wall-clock delta time passed from the stream engine.
            
        Returns:
            dict: Processed mathematical parameters and mutated detection inputs.
        """
        # Edge case handling
        if dt <= 0 or not detections:
            return {
                "density": 0.0,
                "avg_speed": self.global_avg_speed,
                "queue": 0.0,
                "speed_variance": 0.0,
                "vehicles": detections if detections else []
            }

        out_detections = []
        current_speeds = []
        queue_count = 0
        active_ids = set()

        for det in detections:
            track_id = det.get("id")
            if track_id is None:
                out_detections.append(dict(det))
                continue
                
            active_ids.add(track_id)
            bbox = det["bbox"]
            cx, cy = self._get_center(bbox)
            
            speed = 0.0
            
            # If the ID existed in the previous frame, we can calculate speed
            if track_id in self.history:
                prev_x, prev_y = self.history[track_id]
                
                # Raw physical movement vector
                vx = (cx - prev_x) / dt
                vy = (cy - prev_y) / dt
                
                # Abstract screen-agnostic normalization
                raw_speed = normalize_vector(vx, vy, self.settings.frame_width, self.settings.frame_height)
                
                # Robust individual vehicle smoothing
                if track_id not in self.speed_history:
                    self.speed_history[track_id] = RollingMedian(window_size=5)
                    
                self.speed_history[track_id].add(raw_speed)
                speed = self.speed_history[track_id].get()
            
            # Step cache forward
            self.history[track_id] = (cx, cy)
            
            # Check queued threshold condition
            if speed < self.settings.speed_stop_threshold:
                queue_count += 1
                
            current_speeds.append(speed)
            
            # Formulate the response mutated object
            det_out = dict(det)
            det_out["speed"] = speed
            out_detections.append(det_out)
            
        # State cleanup (remove disappeared ghosts)
        stale_ids = [tid for tid in self.history.keys() if tid not in active_ids]
        for tid in stale_ids:
            del self.history[tid]
            self.speed_history.pop(tid, None)

        # High-order aggregates
        density = len(out_detections)
        
        if current_speeds:
            frame_avg_speed = float(np.mean(current_speeds))
            speed_variance = float(np.var(current_speeds))
        else:
            frame_avg_speed = 0.0
            speed_variance = 0.0
            
        # Global exponential MACD smoothing
        self.global_speed_window.append(frame_avg_speed)
        window_avg = float(np.mean(self.global_speed_window))
        self.global_avg_speed = smooth_exponential(
            self.global_avg_speed, 
            window_avg, 
            self.settings.smoothing_alpha
        )

        return {
            "density": float(density),
            "avg_speed": self.global_avg_speed,
            "queue": float(queue_count),
            "speed_variance": speed_variance,
            "vehicles": out_detections
        }
