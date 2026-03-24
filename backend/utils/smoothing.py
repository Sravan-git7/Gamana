"""
Smoothing utilities for tracking and physical phenomena.
Includes KalmanFilter2D for tracking, RollingMedian for outlier rejection,
exponential smoothing, and a basic clamp function.
"""

import numpy as np
from typing import Tuple, List, Optional

class KalmanFilter2D:
    """
    A lightweight 2D Kalman filter using a constant velocity model.
    State representation: [x, y, vx, vy]
    """
    def __init__(self, process_noise: float = 0.01, measurement_noise: float = 1.0, dt: float = 1.0):
        """
        Initialize the Kalman filter.
        
        Args:
            process_noise: The noise associated with the process model.
            measurement_noise: The noise associated with the measurement.
            dt: Time step for the prediction model.
        """
        self.state = np.zeros(4, dtype=np.float32)
        self.P = np.eye(4, dtype=np.float32) * 1000.0
        
        self.F = np.array([
            [1.0, 0.0, dt, 0.0],
            [0.0, 1.0, 0.0, dt],
            [0.0, 0.0, 1.0, 0.0],
            [0.0, 0.0, 0.0, 1.0]
        ], dtype=np.float32)
        
        self.H = np.array([
            [1.0, 0.0, 0.0, 0.0],
            [0.0, 1.0, 0.0, 0.0]
        ], dtype=np.float32)
        
        self.Q = np.eye(4, dtype=np.float32) * process_noise
        self.R = np.eye(2, dtype=np.float32) * measurement_noise

    def predict(self) -> np.ndarray:
        """
        Predict the next state based on the current state and velocity.
        
        Returns:
            np.ndarray: The predicted state [x, y, vx, vy].
        """
        self.state = self.F @ self.state
        self.P = self.F @ self.P @ self.F.T + self.Q
        return self.state

    def update(self, measurement: Tuple[float, float]) -> np.ndarray:
        """
        Update the state with a new measurement.
        
        Args:
            measurement: A tuple containing (x, y) coordinates.
            
        Returns:
            np.ndarray: The updated state [x, y, vx, vy].
        """
        z = np.array(measurement, dtype=np.float32)
        y = z - (self.H @ self.state)
        S = self.H @ self.P @ self.H.T + self.R
        K = self.P @ self.H.T @ np.linalg.inv(S)
        
        self.state = self.state + (K @ y)
        I = np.eye(self.P.shape[0])
        self.P = (I - K @ self.H) @ self.P
        
        return self.state

class RollingMedian:
    """
    A class to calculate the rolling median over a fixed-size window.
    """
    def __init__(self, window_size: int = 5):
        """
        Initialize the rolling median.
        
        Args:
            window_size: The maximum number of elements in the window.
        """
        self.window_size = window_size
        self.values: List[float] = []

    def add(self, value: float) -> None:
        """
        Add a new value to the rolling window.
        
        Args:
            value: The value to add.
        """
        self.values.append(value)
        if len(self.values) > self.window_size:
            self.values.pop(0)

    def get(self) -> float:
        """
        Get the current median of the window.
        
        Returns:
            float: The median value, or 0.0 if the window is empty.
        """
        if not self.values:
            return 0.0
        return float(np.median(self.values))

def smooth_exponential(prev: float, current: float, alpha: float = 0.7) -> float:
    """
    Apply exponential smoothing.
    
    Args:
        prev: The previously smoothed value.
        current: The current raw value.
        alpha: The smoothing factor between 0.0 and 1.0.
        
    Returns:
        float: The smoothed value.
    """
    return alpha * current + (1.0 - alpha) * prev

def clamp(value: float, min_val: float, max_val: float) -> float:
    """
    Clamp a value between a minimum and maximum bound.
    
    Args:
        value: The value to clamp.
        min_val: The lower bound.
        max_val: The upper bound.
        
    Returns:
        float: The clamped value.
    """
    return max(min_val, min(max_val, value))
