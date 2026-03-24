"""
Lightweight ID Tracker Module for Gamana.
Implements distance-based matching without external dependencies for standard tracking.
"""

import math
from backend.config.settings import get_settings

def get_center(bbox: tuple) -> tuple:
    """
    Calculate the center point of a bounding box.
    """
    x1, y1, x2, y2 = bbox
    return ((x1 + x2) / 2.0, (y1 + y2) / 2.0)

class Tracker:
    """
    Assigns and maintains persistent IDs for bounding box detections
    across video frames based on Euclidean distance matching.
    """
    def __init__(self):
        """
        Initialize the Tracker state and load centralized settings.
        """
        self.settings = get_settings()
        self.next_id = 1
        
        # tracks dictionary: { id: {"id": int, "bbox": tuple, "center": tuple, "missed_frames": int} }
        self.tracks = {}

    def update(self, detections: list[dict]) -> list[dict]:
        """
        Assign IDs to new detections and maintain the state of existing tracks.
        
        Args:
            detections: List of detection dictionaries (e.g. from the Detector module).
            
        Returns:
            list[dict]: The input list of detections appended with integer "id" values.
        """
        if not detections and not self.tracks:
            return []

        # Keep track of which existing IDs haven't been matched yet in this frame
        unmatched_track_ids = set(self.tracks.keys())
        
        out_detections = []
        
        for det in detections:
            bbox = det["bbox"]
            center = get_center(bbox)
            
            best_id = None
            best_dist = float('inf')
            
            # Find the closest existing unmatched track within the threshold
            for tid in unmatched_track_ids:
                track = self.tracks[tid]
                tc = track["center"]
                
                # Euclidean distance
                dist = math.hypot(center[0] - tc[0], center[1] - tc[1])
                
                if dist < best_dist and dist < self.settings.max_distance_threshold:
                    best_id = tid
                    best_dist = dist
                    
            if best_id is not None:
                # Match found: Update the track's state
                self.tracks[best_id]["bbox"] = bbox
                self.tracks[best_id]["center"] = center
                self.tracks[best_id]["missed_frames"] = 0
                
                # Remove from matching pool to prevent ID switching
                unmatched_track_ids.remove(best_id)
                assigned_id = best_id
            else:
                # No match found: Create a new track
                assigned_id = self.next_id
                self.next_id += 1
                self.tracks[assigned_id] = {
                    "id": assigned_id,
                    "bbox": bbox,
                    "center": center,
                    "missed_frames": 0
                }
            
            # Prepare the output dictionary mimicking the detection + id
            det_out = dict(det)
            det_out["id"] = assigned_id
            out_detections.append(det_out)
            
        # Track maintenance: increase missed frames and remove stale tracks
        for tid in list(unmatched_track_ids):
            self.tracks[tid]["missed_frames"] += 1
            if self.tracks[tid]["missed_frames"] > self.settings.max_grace_frames:
                del self.tracks[tid]
                
        return out_detections
