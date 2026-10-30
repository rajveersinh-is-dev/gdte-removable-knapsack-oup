"""
Adaptive online algorithm for Non-Stationary Removable Knapsack.
Uses exact rational arithmetic.

Uses a Shadow Ensemble of Virtual Knapsacks to track shifting clearing densities
and dynamically updates the physical GDTE instance.
"""

from typing import List, Dict, Any
from fractions import Fraction
from src.exact_models import ExactItem, ExactKnapsackState
from src.exact_gdte import ExactGuardedDualThresholdEviction

class ExactShadowEnsembleGDTE:
    """
    Maintains K virtual Exact GDTE instances (shadows) acting on the same sequence
    but configured with different static `predicted_theta` values.
    The physical knapsack routes its advice to the shadow currently performing best
    (Follow-The-Leader mechanism).
    """

    def __init__(
        self,
        capacity: Fraction = Fraction(1),
        theta_candidates: List[Fraction] = None,
        gamma: Fraction = Fraction(0),
        alpha: Fraction = Fraction(9, 10)
    ):
        if theta_candidates is None:
            theta_candidates = [Fraction(1), Fraction(2), Fraction(5), Fraction(10), Fraction(20)]

        self.capacity = capacity
        self.gamma = gamma
        self.alpha = alpha
        self.theta_candidates = theta_candidates

        # Virtual shadow instances
        self.shadows = [
            ExactGuardedDualThresholdEviction(capacity=capacity, predicted_theta=theta, gamma=gamma, alpha=alpha)
            for theta in self.theta_candidates
        ]

        # Physical instance initialized with median candidate
        initial_theta = sorted(self.theta_candidates)[len(self.theta_candidates) // 2]
        self.physical_gdte = ExactGuardedDualThresholdEviction(
            capacity=capacity, predicted_theta=initial_theta, gamma=gamma, alpha=alpha
        )

        self.history: List[Dict[str, Any]] = []

    def _select_best_theta(self) -> Fraction:
        """
        Follow-The-Leader selection: Returns the theta belonging to the
        shadow knapsack that currently holds the highest net value.
        """
        best_shadow = max(self.shadows, key=lambda s: s.state.net_value)
        return best_shadow.predicted_theta

    def process_item(self, item: ExactItem) -> bool:
        """
        Processes a single item across shadows and the physical instance.
        """
        # 1. Update all shadows
        for shadow in self.shadows:
            shadow.process_item(item)

        # 2. Update physical instance's prediction dynamically
        best_theta = self._select_best_theta()
        self.physical_gdte.predicted_theta = best_theta

        # 3. Process item physically
        accepted = self.physical_gdte.process_item(item)

        self.history.append({
            "item_id": item.item_id,
            "chosen_theta": best_theta,
            "physical_net_value": self.physical_gdte.state.net_value
        })

        return accepted

    def process_sequence(self, sequence: List[ExactItem]) -> ExactKnapsackState:
        for item in sequence:
            self.process_item(item)
        return self.physical_gdte.state

    @property
    def state(self) -> ExactKnapsackState:
        return self.physical_gdte.state
