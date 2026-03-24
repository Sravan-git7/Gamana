"""
YOLOv8 Detection Module for Gamana.
Implements class filtering, confidence filtering, and duplicate suppression.
"""

import numpy as np
from ultralytics import YOLO
from backend.config.settings import get_settings

def _nms(detections: list[dict], iou_threshold: float = 0.7) -> list[dict]:
    """
    Non-Maximum Suppression to remove overlapping bounding boxes.
    """
    if not detections:
        return []

    # Extract boxes and scores
    boxes = np.array([d["bbox"] for d in detections])
    scores = np.array([d["confidence"] for d in detections])

    x1 = boxes[:, 0]
    y1 = boxes[:, 1]
    x2 = boxes[:, 2]
    y2 = boxes[:, 3]
    areas = (x2 - x1) * (y2 - y1)
    
    # Sort by confidence
    order = scores.argsort()[::-1]
    keep = []
    
    while order.size > 0:
        i = order[0]
        keep.append(detections[i])
        
        if order.size == 1:
            break
            
        xx1 = np.maximum(x1[i], x1[order[1:]])
        yy1 = np.maximum(y1[i], y1[order[1:]])
        xx2 = np.minimum(x2[i], x2[order[1:]])
        yy2 = np.minimum(y2[i], y2[order[1:]])
        
        w = np.maximum(0.0, xx2 - xx1)
        h = np.maximum(0.0, yy2 - yy1)
        inter = w * h
        iou = inter / (areas[i] + areas[order[1:]] - inter)
        
        inds = np.where(iou <= iou_threshold)[0]
        order = order[inds + 1]
        
    return keep

class Detector:
    def __init__(self):
        """
        Initialize the detector by loading the YOLO model and settings.
        """
        # Automatically downloads yolov8n.pt if not present in the current dir
        self.model = YOLO("yolov8n.pt")
        self.settings = get_settings()

    def detect(self, frame: np.ndarray) -> list[dict]:
        """
        Run inference on a frame and apply filtering and duplicate suppression.
        
        Args:
            frame: A numpy array representing the image frame (BGR format from OpenCV).
            
        Returns:
            list[dict]: A list of detection dictionaries, each containing 'bbox', 'class', and 'confidence'.
        """
        if frame is None or frame.size == 0:
            return []
            
        # Run inference
        results = self.model(frame, verbose=False)
        if not results or len(results) == 0:
            return []
            
        raw_detections = []
        for box in results[0].boxes:
            conf = float(box.conf[0].item())
            cls_id = int(box.cls[0].item())
            
            # 1. Apply confidence filtering
            if conf < self.settings.confidence_threshold:
                continue
                
            # 2. Apply class filtering
            if cls_id not in self.settings.valid_classes:
                continue
                
            x1, y1, x2, y2 = box.xyxy[0].tolist()
            raw_detections.append({
                "bbox": (float(x1), float(y1), float(x2), float(y2)),
                "class": cls_id,
                "confidence": conf
            })
            
        # 3. Apply duplicate suppression (IoU > 0.7)
        filtered_detections = _nms(raw_detections, iou_threshold=0.7)
        
        return filtered_detections
