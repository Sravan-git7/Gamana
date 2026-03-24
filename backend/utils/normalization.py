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

def sigmoid_normalize(value: float, midpoint: float = 0.0, k: float = 1.0) -> float:
    """
    Standard logistic sigmoid functional mapping of dynamic values to a rigid (0, 1) scale.
    Provides mathematical bounding without naive hard-stopping.
    """
    try:
        return 1.0 / (1.0 + math.exp(-k * (value - midpoint)))
    except OverflowError:
        return 0.0 if value < midpoint else 1.0

def safe_divide(numerator: float, denominator: float, default: float = 0.0) -> float:
    """
    Safely perform division avoiding zero division errors.
    """
    return numerator / denominator if denominator != 0 else default
