"""
Robust VideoStream module for Gamana.
Provides frames to detector/tracker with built-in looping, FPS pacing, and dt timing.
"""

import cv2
import time
import numpy as np
from typing import Optional, Tuple, Union

from backend.config.settings import get_settings

class VideoStream:
    """
    A lightweight, stable video stream class that handles webcams or video files.
    """
    def __init__(self, source: Union[int, str] = 0):
        """
        Initialize the video stream.
        
        Args:
            source: 0 for webcam or a path string to a video file.
        """
        self.source = source
        self.cap = cv2.VideoCapture(source)
        
        if not self.cap.isOpened():
            raise ValueError(f"Could not open video source: {source}")
            
        settings = get_settings()
        self.target_fps = getattr(settings, 'fps', 30.0)
        self.frame_width = getattr(settings, 'frame_width', 1280)
        self.frame_height = getattr(settings, 'frame_height', 720)
        
        self._last_ts: Optional[float] = None
        self._frame_count: int = 0

    def is_opened(self) -> bool:
        """
        Check if the video capture is correctly opened.
        """
        return self.cap.isOpened()

    def read(self) -> Tuple[bool, Optional[np.ndarray], float]:
        """
        Read the next frame from the stream.
        Handles looping for file sources and frame pacing.
        
        Returns:
            Tuple containing (success status, frame array, dt in seconds).
        """
        ok, frame = self.cap.read()
        
        if not ok:
            if isinstance(self.source, str):
                # Loop video file for demo purposes
                self.reset()
                ok, frame = self.cap.read()
            
            if not ok:
                return False, None, 0.0
                
        # Resize frame based on settings
        frame = cv2.resize(frame, (self.frame_width, self.frame_height))
        
        # Compute dt using wall-clock time
        now = time.time()
        if self._last_ts is None:
            dt = 1.0 / self.target_fps
        else:
            dt = now - self._last_ts
            
        self._last_ts = now
        
        # Basic frame pacing
        if dt < (1.0 / self.target_fps):
            time.sleep((1.0 / self.target_fps) - dt)
            
        self._frame_count += 1
        
        return True, frame, dt

    def reset(self) -> None:
        """
        Reset the video stream to the beginning (for files) and reset timers.
        """
        if isinstance(self.source, str) and self.cap.isOpened():
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            
        self._last_ts = None
        self._frame_count = 0

    def release(self) -> None:
        """
        Safely release the video capture resource.
        """
        if self.cap and self.cap.isOpened():
            self.cap.release()
