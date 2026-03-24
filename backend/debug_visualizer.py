"""
Gamana Debug Visualizer.
Upgraded to support video file input and rich tracking HUD overlays.
"""
import cv2
import sys
import os

# Ensure Gamana project root is in sys.path so 'from backend.*' works flawlessly
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.modules.video_stream import VideoStream
from backend.modules.detector import Detector
from backend.modules.tracker import Tracker

def main():
    print("Initialize Gamana Debug Visualizer...")
    
    # Check for demo video first
    video_path = os.path.join(os.path.dirname(__file__), "demo", "video1.mp4")
    
    if os.path.exists(video_path):
        print(f"Loading video file: {video_path}")
        video = VideoStream(video_path)
    else:
        print(f"WARNING: Video file not found at {video_path}")
        print("Falling back to webcam (0)...")
        video = VideoStream(0)
        
    detector = Detector()
    tracker = Tracker()

    # Pre-configure window resolution for stability
    cv2.namedWindow("Gamana View", cv2.WINDOW_NORMAL)
    cv2.resizeWindow("Gamana View", 900, 600)

    print("Opening feed. Press ESC to exit.")
    while True:
        ok, frame, dt = video.read()
        if not ok:
            print("Failed to read frame or Video stream ended.")
            break

        detections = detector.detect(frame)
        tracked = tracker.update(detections)
        count = len(tracked)

        # Draw Object Overlays
        for item in tracked:
            bbox = item["bbox"]
            obj_id = item["id"]
            
            x1, y1, x2, y2 = map(int, bbox)
            
            # Green tracking box
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            
            # Filled black label background
            cv2.rectangle(frame, (x1, y1 - 20), (x1 + 60, y1), (0, 0, 0), -1)
            
            # White ID text
            cv2.putText(
                frame,
                f"ID:{obj_id}",
                (x1 + 5, y1 - 5),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (255, 255, 255),
                1
            )

        # Draw Global HUD Metrics
        if dt > 0:
            fps = int(1.0 / dt)
            cv2.putText(frame, f"FPS:{fps}", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
                        
        cv2.putText(frame, f"Vehicles:{count}", (10, 60),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)

        cv2.imshow("Gamana View", frame)

        if cv2.waitKey(1) & 0xFF == 27:
            print("ESC key detected. Shutting down...")
            break

    video.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
