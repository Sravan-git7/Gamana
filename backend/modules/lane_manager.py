"""
Lane Management Engine for Gamana.
Provides robust polygon-based geographical tracking to assign vehicles to specific lanes.
"""

import cv2
import numpy as np

class LaneManager:
    """
    Manages custom polygon territories mapped to road lanes.
    Performs ultra-fast geographic assignment for YOLO detections.
    """
    def __init__(self):
        self.lanes = {}

    def add_lane(self, lane_id: str, polygon: list):
        """
        Register a new geographical lane boundary.
        
        Args:
            lane_id (str): Unique string identifier for the lane.
            polygon (list): List of (x, y) coordinate tuples defining the perimeter.
        """
        # Convert to strict int32 numpy format required by OpenCV geometry functions
        self.lanes[lane_id] = np.array(polygon, dtype=np.int32)

    def get_lane(self, center: tuple) -> str | None:
        """
        Mathematically verify which polygon perimeter encapsulates the given point.
        """
        for lane_id, poly in self.lanes.items():
            # False parameter optimizes for boolean insideness without distance computation
            if cv2.pointPolygonTest(poly, center, False) >= 0:
                return lane_id
        return None

    def assign(self, detections: list[dict]) -> list[dict]:
        """
        Inject a spatial `lane_id` tag into a stack of tracking dictionaries.
        """
        out_detections = []
        for det in detections:
            bbox = det.get("bbox")
            if not bbox:
                out_detections.append(dict(det))
                continue
                
            x1, y1, x2, y2 = bbox
            cx = (x1 + x2) / 2.0
            cy = (y1 + y2) / 2.0
            center = (cx, cy)
            
            det_out = dict(det)
            det_out["lane_id"] = self.get_lane(center)
            out_detections.append(det_out)
            
        return out_detections
