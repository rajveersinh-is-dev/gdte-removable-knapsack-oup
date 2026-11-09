"""
Capacity Overflow Fragmentation Engine.

This engine streams adversarial micro-items into both float64 and fractions.Fraction
knapsack trackers in parallel. It computes empirical fragmentation gaps,
tracking precision loss in capacity tracking that leads to premature sub-optimal item eviction.
"""

from fractions import Fraction
from typing import List, Dict, Any, Tuple
from src.vector_exact_models import ExactVectorItem
import numpy as np

class VectorFloatOverflowTracker:
    def __init__(self, n_dims: int, float_tolerance: float = 1e-12):
        self.n_dims = n_dims
        self.float_tolerance = float_tolerance

    def track_fragmentation(self, trace: List[ExactVectorItem], capacities: List[Fraction]) -> Dict[str, Any]:
        """
        Steps through the trace item by item.
        Identifies specific items that are rejected/evicted purely because float sum
        precision > float capacity when rational exact math proves it should fit perfectly.

        Note: We are not running the full GDTE algorithm here, just the base capacity tracking
        assuming an algorithm tries to pack items sequentially without eviction for simplicity
        of measuring float overflow.
        """
        # Exact Rational State
        exact_current_weights = [Fraction(0) for _ in range(self.n_dims)]
        exact_packed = []
        exact_value = Fraction(0)

        # Float64 State
        float_current_weights = np.zeros(self.n_dims, dtype=np.float64)
        float_packed = []
        float_value = 0.0

        float_capacities = np.array([float(c) for c in capacities], dtype=np.float64)

        gap_items_count = 0
        divergence_index = -1
        value_loss_fraction = Fraction(0)

        for idx, item in enumerate(trace):
            item_exact_weights = item.weights
            item_float_weights = np.array([float(w) for w in item_exact_weights], dtype=np.float64)

            # Check if exact rational fits
            exact_fits = True
            for j in range(self.n_dims):
                if exact_current_weights[j] + item_exact_weights[j] > capacities[j]:
                    exact_fits = False
                    break

            # Check if float fits
            float_fits = True
            for j in range(self.n_dims):
                # Float check with tolerance
                if float_current_weights[j] + item_float_weights[j] > float_capacities[j] + self.float_tolerance:
                    float_fits = False
                    break

            # Record divergence
            if exact_fits and not float_fits:
                gap_items_count += 1
                value_loss_fraction += item.value
                if divergence_index == -1:
                    divergence_index = idx

            # Pack item into exact state if it fits
            if exact_fits:
                for j in range(self.n_dims):
                    exact_current_weights[j] += item_exact_weights[j]
                exact_packed.append(item)
                exact_value += item.value

            # Pack item into float state if it fits
            if float_fits:
                for j in range(self.n_dims):
                    float_current_weights[j] += item_float_weights[j]
                float_packed.append(item)
                float_value += float(item.value)

        return {
            "gap_items_count": gap_items_count,
            "value_loss_fraction": value_loss_fraction,
            "divergence_index": divergence_index,
            "exact_final_value": exact_value,
            "float_final_value": float_value,
            "exact_weights": exact_current_weights,
            "float_weights": float_current_weights.tolist()
        }
