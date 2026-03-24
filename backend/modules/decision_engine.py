"""
Decision Engine for Gamana.
Computes traffic light allocations using a multi-lane weighted pressure model.
Ensures deterministic, mathematically sound phase selection.
"""

from backend.config.settings import get_settings
from backend.utils.normalization import safe_divide

class DecisionEngine:
    """
    Integrates the full pressure module to distribute green time fairly
    across competing lanes based on queue, density, and intelligence metrics.
    """
    def __init__(self):
        """Initialize the decision engine with centralized settings."""
        self.settings = get_settings()
        
        # Predictive pressure constants
        self.alpha = self.settings.alpha
        self.beta = self.settings.beta
        self.gamma = self.settings.gamma
        self.dist_weights = self.settings.disturbance_weights
        
        # Statutory constraints
        self.min_green = self.settings.min_green_time
        self.max_green = self.settings.max_green_time

    def compute(self, lanes_data: list[dict]) -> list[dict]:
        """
        Calculate algorithmic green time allocations based on multi-factor pressure.
        
        Args:
            lanes_data: List of dictionaries describing lane metrics and disturbances.
            
        Returns:
            list[dict]: Array of formatted lane output actions and explainable reasons.
        """
        if not lanes_data:
            return []
            
        lane_pressures = []
        total_p = 0.0
        
        # Phase 1: Compute absolute localized pressure for each component
        for lane in lanes_data:
            dist_data = lane.get("disturbances", {})
            pb = dist_data.get("phantom_braking", 0.0)
            qg = dist_data.get("queue_build_up", 0.0)
            sg = dist_data.get("stop_go", 0.0)
            im = dist_data.get("imbalance", 0.0)
            
            w1 = self.dist_weights.get("phantom_braking", 0.3)
            w2 = self.dist_weights.get("queue_build_up", 0.3)
            w3 = self.dist_weights.get("stop_go", 0.2)
            w4 = self.dist_weights.get("imbalance", 0.2)
            
            # Aggregate disturbance penalty (D)
            D = (w1 * pb) + (w2 * qg) + (w3 * sg) + (w4 * im)
            
            density = lane.get("density", 0.0)
            queue = lane.get("queue", 0.0)
            
            # Sub-components of Total Pressure (P)
            c_den = self.alpha * density
            c_que = self.beta * queue
            c_dist_pb = self.gamma * w1 * pb
            c_dist_qg = self.gamma * w2 * qg
            c_dist_sg = self.gamma * w3 * sg
            c_dist_im = self.gamma * w4 * im
            
            P = c_den + c_que + (self.gamma * D)
            total_p += P
            
            # Calculate programmatic "explainability" reason
            factors = {
                "High Density": c_den,
                "Queue Build-up": c_que + c_dist_qg,
                "Phantom Braking": c_dist_pb,
                "Stop-and-Go Waves": c_dist_sg,
                "Lane Imbalance": c_dist_im
            }
            primary_reason = max(factors, key=factors.get) if P > 0 else "Optimal flow"
            
            lane_pressures.append({
                "id": lane["id"],
                "raw_P": P,
                "primary": primary_reason
            })
            
        # Phase 2: System Equilibrium and Timings Matrix
        out_lanes = []
        for lp in lane_pressures:
            # Normalized proportion T_i
            T_i = safe_divide(lp["raw_P"], total_p, default=1.0 / len(lanes_data))
            
            # Absolute baseline extension
            G_i = self.min_green + (self.max_green - self.min_green) * T_i
            
            # Statutory fairness constraint
            G_i = max(self.min_green, int(round(G_i)))
            
            out_lanes.append({
                "id": lp["id"],
                "pressure": round(lp["raw_P"], 3),
                "green_time": G_i,
                "reason": {
                    "primary": lp["primary"],
                    "pressure": round(lp["raw_P"], 3)
                }
            })
            
        return out_lanes
