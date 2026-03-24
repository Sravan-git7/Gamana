"""
Gamana Debug Visualizer and Interactive Lane Mapper.
Upgraded to support video file input, rich tracking HUD overlays, 
and click-based interactive polygon lane drawing.
"""
import cv2
import sys
import os
import numpy as np

# Ensure Gamana project root is in sys.path so 'from backend.*' works flawlessly
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.modules.video_stream import VideoStream
from backend.modules.detector import Detector
from backend.modules.tracker import Tracker
from backend.modules.lane_manager import LaneManager

points = []
# Preloaded lane based on user config
lanes = {
    "lane_1": [(311, 712), (572, 110), (644, 102), (647, 66), (720, 59), (796, 112), (1271, 536), (1273, 714), (310, 710)],
}
current_lane_id = 2

def mouse_callback(event, x, y, flags, param):
    """Callback for registering user clicks onto the active frame."""
    global points

    if event == cv2.EVENT_LBUTTONDOWN:
        points.append((x, y))
        print(f"Point added: {(x, y)}")

def main():
    global points, lanes, current_lane_id
    
    print("Initialize Gamana Graphical Lane Mapper...")
    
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
    lane_manager = LaneManager()

    cv2.namedWindow("Gamana View", cv2.WINDOW_NORMAL)
    cv2.resizeWindow("Gamana View", 900, 600)
    cv2.setMouseCallback("Gamana View", mouse_callback)

    print("\n-------------------------------------------")
    print("Opening feed. Interactive Controls:")
    print(" -> Click to add points")
    print(" -> Press 'n' to finalize an autonomous lane")
    print(" -> Press 'c' to clear current points")
    print(" -> Press 'q' to quit and print configurations")
    print("-------------------------------------------\n")
    
    while True:
        ok, frame, dt = video.read()
        if not ok:
            print("Failed to read frame or Video stream ended.")
            break

        detections = detector.detect(frame)
        tracked = tracker.update(detections)
        
        # Sync interactive GUI lanes to the Mathematical LaneManager in real-time
        lane_manager.lanes.clear()
        for l_id, pts in lanes.items():
            lane_manager.add_lane(l_id, pts)
            
        tracked = lane_manager.assign(tracked)
        
        # FILTER: If lanes are defined, only show and count vehicles inside them
        if lanes:
            tracked = [item for item in tracked if item.get("lane_id") is not None]
            
        count = len(tracked)

        # Draw Object Overlays
        for item in tracked:
            bbox = item["bbox"]
            obj_id = item["id"]
            lane_tag = item.get("lane_id")
            
            x1, y1, x2, y2 = map(int, bbox)
            
            # Green tracking box and black backing
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.rectangle(frame, (x1, y1 - 20), (x1 + 60, y1), (0, 0, 0), -1)
            
            display_text = f"ID:{obj_id}" + (f" [{lane_tag}]" if lane_tag else "")
            
            # White ID text
            cv2.putText(
                frame, display_text, (x1 + 5, y1 - 5),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1
            )

        # Draw Global HUD Metrics
        if dt > 0:
            fps = int(1.0 / dt)
            cv2.putText(frame, f"FPS:{fps}", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        cv2.putText(frame, f"Vehicles:{count}", (10, 60),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)

        # --- DRAW ACTIVE POINTS + LINES ---
        for p in points:
            cv2.circle(frame, p, 5, (0, 0, 255), -1)

        if len(points) > 1:
            cv2.polylines(frame, [np.array(points)], False, (0, 255, 255), 2)

        # --- DRAW SAVED LANES ---
        for lane_id, pts in lanes.items():
            pts_np = np.array(pts, np.int32)
            cv2.polylines(frame, [pts_np], True, (255, 0, 0), 2)
            
            cx = pts[0][0]
            cy = pts[0][1]
            cv2.putText(frame, lane_id,
                (cx, cy - 10), cv2.FONT_HERSHEY_SIMPLEX,
                0.6, (255, 0, 0), 2
            )

        cv2.imshow("Gamana View", frame)

        # --- LOGICAL KEYBIND CONTROLS ---
        key = cv2.waitKey(1) & 0xFF
        
        if key == ord('n'):
            if len(points) >= 3:
                lane_name = f"lane_{current_lane_id}"
                lanes[lane_name] = points.copy()
                print(f"Lane {current_lane_id} saved: {points}")
                current_lane_id += 1
                points.clear()
            else:
                print("Cannot save lane. Need at least 3 points to form a polygon.")
                
        elif key == ord('c'):
            print("Clearing current points...")
            points.clear()
            
        elif key == ord('q'):
            print("Shutting down live feed...")
            break

    video.release()
    cv2.destroyAllWindows()
    
    # Export for configuration
    print("\n✅ --- FINAL SAVED LANES DICTIONARY ---")
    print("Copy this map securely into your config/settings.py:\n")
    print("lanes = {")
    for k, v in lanes.items():
        print(f'    "{k}": {v},')
    print("}\n")

if __name__ == "__main__":
    main()
