"""
Adaptive online algorithm for Non-Stationary Vector Removable Knapsack.

Uses a Shadow Ensemble of Virtual Vector Knapsacks to track shifting dual prices
and dynamically updates the physical Vector GDTE instance.
"""

from typing import List, Dict, Any
import numpy as np
from src.vector_models import VectorItem, VectorKnapsackState
from src.vector_gdte import VectorGuardedDualThresholdEviction

class VectorShadowEnsembleGDTE:
    """
    Maintains K virtual Vector GDTE instances (shadows) acting on the same sequence
    but configured with different static `predicted_dual_prices` arrays.
    The physical knapsack routes its advice to the shadow currently performing best
    (Follow-The-Leader mechanism).
    """

    def __init__(
        self,
        capacities: np.ndarray,
        dual_price_candidates: List[np.ndarray] = None,
        gamma: float = 0.0,
        alpha: float = 0.9
    ):
        if dual_price_candidates is None:
            # Provide some default uniform candidates if none are specified
            n_dims = len(capacities)
            dual_price_candidates = [
                np.full(n_dims, 1.0),
                np.full(n_dims, 5.0),
                np.full(n_dims, 10.0),
                np.full(n_dims, 20.0),
            ]

        self.capacities = capacities.astype(float)
        self.gamma = gamma
        self.alpha = alpha
        self.dual_price_candidates = dual_price_candidates

        # Virtual shadow instances
        self.shadows = [
            VectorGuardedDualThresholdEviction(
                capacities=self.capacities,
                predicted_dual_prices=prices,
                gamma=self.gamma,
                alpha=self.alpha
            )
            for prices in self.dual_price_candidates
        ]

        # Physical instance initialized with the first candidate (or a heuristic central candidate)
        initial_prices = self.dual_price_candidates[0]
        self.physical_gdte = VectorGuardedDualThresholdEviction(
            capacities=self.capacities,
            predicted_dual_prices=initial_prices,
            gamma=self.gamma,
            alpha=self.alpha
        )

        self.history: List[Dict[str, Any]] = []

    def _select_best_prices(self) -> np.ndarray:
        """
        Follow-The-Leader selection: Returns the dual prices belonging to the
        shadow knapsack that currently holds the highest net value.
        """
        best_shadow = max(self.shadows, key=lambda s: s.state.net_value)
        return best_shadow.predicted_dual_prices

    def process_sequence(self, sequence: List[VectorItem]) -> VectorKnapsackState:
        for item in sequence:
            self._handle_arrival(item)
        return self.physical_gdte.state

    def _handle_arrival(self, item: VectorItem):
        """
        Processes a single vector item across shadows and the physical instance.
        """
        # 1. Update all shadows
        for shadow in self.shadows:
            shadow._handle_arrival(item)

        # 2. Update physical instance's prediction dynamically
        best_prices = self._select_best_prices()
        self.physical_gdte.predicted_dual_prices = best_prices

        # 3. Process item physically
        # (Assuming _handle_arrival processes and modifies the internal state)
        self.physical_gdte._handle_arrival(item)

        self.history.append({
            "item_id": item.item_id,
            "chosen_dual_prices": best_prices,
            "physical_net_value": self.physical_gdte.state.net_value
        })

    @property
    def state(self) -> VectorKnapsackState:
        return self.physical_gdte.state
