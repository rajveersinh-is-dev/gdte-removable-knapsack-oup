"""
Adaptive online algorithm for Non-Stationary Vector Knapsack using exact rational arithmetic.

Employs a multidimensional Shadow Ensemble to track shifting dual price distributions
and dynamically reconfigures the physical Exact Vector GDTE instance.
"""

from typing import List, Dict, Any
from fractions import Fraction
from src.vector_exact_models import ExactVectorItem, ExactVectorKnapsackState
from src.vector_exact_gdte import ExactVectorGuardedDualThresholdEviction


class ExactVectorShadowEnsembleGDTE:
    """
    Maintains K virtual Exact Vector GDTE instances (shadows) under different
    predicted dual price vectors. The physical multidimensional knapsack routes
    decisions based on the dual prices of the best-performing shadow.
    """

    def __init__(
        self,
        capacities: List[Fraction],
        dual_candidates: List[List[Fraction]],
        gamma: Fraction = Fraction(0),
        alpha: Fraction = Fraction(9, 10)
    ):
        if not dual_candidates:
            raise ValueError("Must provide at least one dual candidate vector.")

        self.capacities = capacities
        self.dual_candidates = dual_candidates
        self.gamma = gamma
        self.alpha = alpha

        self.shadows = [
            ExactVectorGuardedDualThresholdEviction(
                capacities=self.capacities,
                predicted_dual_prices=duals,
                gamma=self.gamma,
                alpha=self.alpha
            )
            for duals in self.dual_candidates
        ]

        # Initialize physical instance with the first candidate (or arbitrary)
        initial_duals = self.dual_candidates[0]
        self.physical_gdte = ExactVectorGuardedDualThresholdEviction(
            capacities=self.capacities,
            predicted_dual_prices=initial_duals,
            gamma=self.gamma,
            alpha=self.alpha
        )

        self.history: List[Dict[str, Any]] = []

    def _select_best_duals(self) -> List[Fraction]:
        """
        Follow-The-Leader selection: Returns the dual prices of the
        shadow knapsack that currently holds the highest net value.
        """
        best_shadow = max(self.shadows, key=lambda s: s.state.net_value)
        return best_shadow.predicted_dual_prices

    def process_item(self, item: ExactVectorItem) -> bool:
        """
        Processes a single item across all shadows and the physical vector knapsack.
        """
        # 1. Update all shadows
        for shadow in self.shadows:
            shadow.process_item(item)

        # 2. Update physical instance's prediction dynamically
        best_duals = self._select_best_duals()
        self.physical_gdte.predicted_dual_prices = best_duals

        # 3. Process item physically
        accepted = self.physical_gdte.process_item(item)

        self.history.append({
            "item_id": item.item_id,
            "chosen_duals": best_duals,
            "physical_net_value": self.physical_gdte.state.net_value
        })

        return accepted

    def process_sequence(self, sequence: List[ExactVectorItem]) -> ExactVectorKnapsackState:
        for item in sequence:
            self.process_item(item)
        return self.physical_gdte.state

    @property
    def state(self) -> ExactVectorKnapsackState:
        return self.physical_gdte.state
