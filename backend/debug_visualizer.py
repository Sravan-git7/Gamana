"""
Gamana Debug Visualizer.
Provides a live visual feed of YOLO detections and ID tracking logic.
Does not affect the main API. Safe for local Hackathon demonstration.
"""

import cv2
import sys

# Ensure imports work whether run from project root or backend dir
try:
    from backend.modules.video_stream import VideoStream
    from backend.modules.detector import Detector
    from backend.modules.tracker import Tracker
except ModuleNotFoundError:
    from modules.video_stream import VideoStream
    from modules.detector import Detector
    from modules.tracker import Tracker

def main():
    print("Initialize Gamana Debug Visualizer...")
    video = VideoStream(0)
    detector = Detector()
    tracker = Tracker()

    print("Opening webcam. Press ESC to exit.")
    while True:
        ok, frame, dt = video.read()
        if not ok:
            print("Failed to read frame or Video stream ended.")
            break

        # Pipeline
        detections = detector.detect(frame)
        tracked = tracker.update(detections)

        # Draw overlays
        for item in tracked:
            bbox = item["bbox"]
            obj_id = item["id"]
            
            x1, y1, x2, y2 = map(int, bbox)
            
            # Draw standard green tracking box
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            
            # Draw ID label above box
            cv2.putText(
                frame,
                f"ID: {obj_id}",
                (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (0, 255, 0),
                2
            )

        # Render display
        cv2.imshow("Gamana Debug View", frame)

        # Exit condition (ESC key)
        if cv2.waitKey(1) & 0xFF == 27:
            print("ESC key detected. Shutting down...")
            break

    # Safely release hardware
    video.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
