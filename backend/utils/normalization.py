"""
Normalization utilities for Gamana math logic.
"""
import math

def normalize_vector(vx: float, vy: float, width: int, height: int) -> float:
    """
    Normalize a raw pixel velocity vector to screen-agnostic dimensions.
    
    Rule: sqrt((vx / W)^2 + (vy / H)^2)
    """
    if width <= 0 or height <= 0:
        return 0.0
    return math.sqrt((vx / float(width))**2 + (vy / float(height))**2)
