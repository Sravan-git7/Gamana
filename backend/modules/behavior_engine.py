"""
Core Intelligence Layer for Gamana.
Implements time-series based mathematical detection of macro traffic disturbances.
"""

import numpy as np
from collections import deque

from backend.utils.normalization import sigmoid_normalize
from backend.config.settings import get_settings

class BehaviorEngine:
    """
    Engine for translating raw density and velocity metrics into high-level
    behavioral indicators (e.g., Phantom Braking, Stop-Go waves).
    Operates strictly on continuous mathematical normalization rather than naive rules.
    """
    def __init__(self):
        """Initialize the temporal queues and settings linking."""
        self.settings = get_settings()
        self.speed_history = deque(maxlen=15)
        self.queue_history = deque(maxlen=15)

    def detect(self, features: dict) -> dict:
        """
        Process current frame features and compare against rolling history.
        
        Args:
            features: Dictionary containing "avg_speed", "queue", "speed_variance".
            
        Returns:
            dict: Probabilistic (0 to 1) scoring for disturbances.
        """
        avg_speed = features.get("avg_speed", 0.0)
        queue = features.get("queue", 0.0)
        variance = features.get("speed_variance", 0.0)

        self.speed_history.append(avg_speed)
        self.queue_history.append(queue)

        # Baseline default output bundle
        out = {
            "phantom_braking": 0.0,
            "queue_build_up": 0.0,
            "stop_go": 0.0,
            "imbalance": 0.0
        }

        # Ensure temporal stability exists before performing calculus
        if len(self.speed_history) < 2:
            return out

        # 1. Phantom Braking Detection
        # Identify sharp deceleration waves combined with chaotic variance
        dv = self.speed_history[-2] - avg_speed
        score_raw_pb = 0.7 * dv + 0.3 * variance
        out["phantom_braking"] = sigmoid_normalize(
            score_raw_pb,
            midpoint=self.settings.phantom_speed_drop_threshold,
            k=self.settings.sigmoid_k * 5.0 # Amplify sensitivity manually
        )

        # 2. Queue Build-up Dynamics
        # Derivative of vehicle aggregation
        dq = queue - self.queue_history[-2]
        score_raw_q = 0.6 * queue + 0.4 * dq
        out["queue_build_up"] = sigmoid_normalize(
            score_raw_q,
            midpoint=self.settings.queue_growth_threshold,
            k=self.settings.sigmoid_k
        )

        # 3. Stop-and-Go Oscillations
        # Zero-crossings metric over the sequence
        if len(self.speed_history) >= 3:
            speeds = list(self.speed_history)
            deltas = [speeds[i] - speeds[i - 1] for i in range(1, len(speeds))]
            crossings = sum(
                1 for i in range(1, len(deltas)) 
                if (deltas[i - 1] > 0 and deltas[i] < 0) or (deltas[i - 1] < 0 and deltas[i] > 0)
            )
            out["stop_go"] = sigmoid_normalize(
                float(crossings),
                midpoint=2.0, # Generally alarming if >= 2 oscillations
                k=self.settings.sigmoid_k * 2.0
            )

        # 4. Lane Imbalance
        # Simplified global variance proxy
        out["imbalance"] = sigmoid_normalize(
            variance,
            midpoint=self.settings.imbalance_threshold,
            k=self.settings.sigmoid_k * 3.0
        )

        return out
