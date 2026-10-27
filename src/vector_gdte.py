"""
Vector Guarded Dual-Threshold Eviction (Vector GDTE) Algorithm.

Extends the GDTE framework to multi-dimensional resource constraints.
"""

from typing import List, Tuple
import math
import numpy as np
from src.vector_models import VectorItem, VectorKnapsackState


class VectorGuardedDualThresholdEviction:
    def __init__(
        self,
        capacities: np.ndarray,
        predicted_dual_prices: np.ndarray,
        gamma: float = 0.0,
        alpha: float = 0.9,
    ):
        self.capacities = capacities.astype(float)
        self.predicted_dual_prices = predicted_dual_prices.astype(float)
        self.gamma = gamma
        self.alpha = alpha

        # mu(gamma) = (1 + sqrt(5 + 4*gamma)) / 2
        self.mu = (1.0 + math.sqrt(5.0 + 4.0 * gamma)) / 2.0

        self.state = VectorKnapsackState(capacities=self.capacities.copy(), items=[])

    def _is_core(self, item: VectorItem) -> bool:
        """
        An item is 'core' if its scalarized value density >= alpha * 1.0 (scaled relative to dual prices).
        In the scalar case, rho >= alpha * theta_hat.
        Here, dual_prices already represent theta_hat per dimension.
        So density is v / (w dot theta_hat). We want v / (w dot theta_hat) >= alpha.
        """
        return item.scalarized_density(self.predicted_dual_prices) >= self.alpha

    def process_sequence(self, sequence: List[VectorItem]) -> VectorKnapsackState:
        for item in sequence:
            self.process_item(item)
        return self.state

    def process_item(self, arriving_item: VectorItem) -> bool:
        eps = 1e-10
        # If it physically cannot fit even if empty
        if np.any(arriving_item.weights > self.capacities + eps):
            return False

        # Check if it fits without eviction
        if np.all(self.state.remaining_capacities + eps >= arriving_item.weights):
            self.state.items.append(arriving_item)
            return True

        # Need to find an eviction set. We sort current items by scalarized density ascending (worst first).
        # We try to greedily remove items until the arriving item fits, but only remove items that help.

        # Sort state items by scalarized density
        current_items_sorted = sorted(
            self.state.items,
            key=lambda it: it.scalarized_density(self.predicted_dual_prices)
        )

        eviction_set = []
        eviction_set_weights = np.zeros_like(self.capacities)
        eviction_set_value = 0.0

        can_fit = False
        deficit = np.maximum(0.0, arriving_item.weights - self.state.remaining_capacities)

        for it in current_items_sorted:
            # Only evict if this item provides capacity in a dimension where we still have a deficit
            helps = False
            for j in range(len(self.capacities)):
                if eviction_set_weights[j] < deficit[j] - eps and it.weights[j] > eps:
                    helps = True
                    break

            if helps:
                eviction_set.append(it)
                eviction_set_weights += it.weights
                eviction_set_value += it.value

                # Check if it now fits
                if np.all(eviction_set_weights >= deficit - eps):
                    can_fit = True
                    break

        if not can_fit:
            return False

        # Check eviction conditions
        is_arriving_core = self._is_core(arriving_item)

        # Determine if all items in eviction set are fallback
        all_fallback = all(not self._is_core(it) for it in eviction_set)

        can_evict = False
        if is_arriving_core and all_fallback:
            # Upgrade condition: strictly profitable after penalty
            if arriving_item.value >= (1.0 + self.gamma) * eviction_set_value + eps:
                can_evict = True
        else:
            # Golden ratio barrier for core evicting core, or fallback evicting anything
            if arriving_item.value >= (self.mu + self.gamma) * eviction_set_value + eps:
                can_evict = True

        if can_evict:
            # Execute eviction
            for it in eviction_set:
                self.state.items.remove(it)
            self.state.items.append(arriving_item)
            self.state.cumulative_penalty += self.gamma * eviction_set_value
            return True

        return False
