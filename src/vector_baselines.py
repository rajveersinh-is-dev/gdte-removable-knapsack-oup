"""
Baselines for multidimensional knapsack.
"""

from typing import List
import numpy as np
from src.vector_models import VectorItem, VectorKnapsackState


class VectorGreedyNoEviction:
    """Accepts items greedily if they fit, no eviction."""
    def __init__(self, capacities: np.ndarray):
        self.capacities = capacities.astype(float)
        self.state = VectorKnapsackState(capacities=self.capacities.copy(), items=[])

    def process_sequence(self, sequence: List[VectorItem]) -> VectorKnapsackState:
        eps = 1e-10
        for item in sequence:
            if np.all(self.state.remaining_capacities + eps >= item.weights):
                self.state.items.append(item)
        return self.state


class VectorStaticThreshold:
    """Accepts items only if their scalarized density >= threshold, no eviction."""
    def __init__(self, capacities: np.ndarray, dual_prices: np.ndarray, threshold: float = 1.0):
        self.capacities = capacities.astype(float)
        self.dual_prices = dual_prices.astype(float)
        self.threshold = threshold
        self.state = VectorKnapsackState(capacities=self.capacities.copy(), items=[])

    def process_sequence(self, sequence: List[VectorItem]) -> VectorKnapsackState:
        eps = 1e-10
        for item in sequence:
            if item.scalarized_density(self.dual_prices) >= self.threshold:
                if np.all(self.state.remaining_capacities + eps >= item.weights):
                    self.state.items.append(item)
        return self.state
