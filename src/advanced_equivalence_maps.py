"""
Advanced Equivalence Maps

Provides dominance pruning for exhaustive multi-dimensional knapsack search.
This strictly trims the exponential branch space by comparing offline potential
and online knapsack state without violating sequence-dependence constraints.
"""

from typing import List, Dict
from fractions import Fraction
from src.vector_exact_models import ExactVectorItem
from src.vector_exact_gdte import ExactVectorGuardedDualThresholdEviction

class DominancePruningEngine:
    def __init__(self, capacities: List[Fraction], gamma: Fraction = Fraction(0)):
        self.capacities = capacities
        self.gamma = gamma

    def _simulate_path(self, path: List[ExactVectorItem]) -> ExactVectorGuardedDualThresholdEviction:
        """
        Simulates GDTE execution on a specific path.
        Uses generic high predicted dual prices for consistent adversarial evaluation.
        """
        # Generic adversarial prediction to force GDTE logic
        pred_duals = [Fraction(100)] * len(self.capacities)

        gdte = ExactVectorGuardedDualThresholdEviction(
            capacities=self.capacities,
            predicted_dual_prices=pred_duals,
            gamma=self.gamma
        )
        gdte.process_sequence(path)
        return gdte

    def prune(self, paths: List[List[ExactVectorItem]]) -> List[List[ExactVectorItem]]:
        """
        Filters paths by discarding those strictly dominated.

        A path A dominates path B if:
        1. A and B consist of the exact same multi-set of offline items (frozenset of counts).
        2. A's online knapsack net value >= B's online knapsack net value.
        3. A's cumulative penalty <= B's cumulative penalty.
        4. A's current weights are pointwise <= B's current weights.
        """
        # Group paths by their exact multi-set of arrived items
        grouped_paths: Dict[tuple, List[List[ExactVectorItem]]] = {}
        for path in paths:
            # We use sorted item IDs to represent the multiset of offline items
            multiset_key = tuple(sorted(it.item_id for it in path))
            if multiset_key not in grouped_paths:
                grouped_paths[multiset_key] = []
            grouped_paths[multiset_key].append(path)

        pruned_paths = []

        for multiset_key, path_group in grouped_paths.items():
            # For each path, simulate its execution
            simulations = []
            for path in path_group:
                gdte = self._simulate_path(path)
                simulations.append((path, gdte))

            # Find pareto frontier within this multi-set group
            keep = [True] * len(simulations)
            for i, (path_a, gdte_a) in enumerate(simulations):
                if not keep[i]: continue

                for j, (path_b, gdte_b) in enumerate(simulations):
                    if i == j or not keep[j]: continue

                    # Does A dominate B?
                    val_a = gdte_a.state.net_value
                    val_b = gdte_b.state.net_value

                    pen_a = gdte_a.state.cumulative_penalty
                    pen_b = gdte_b.state.cumulative_penalty

                    weights_a = gdte_a.state.current_weights
                    weights_b = gdte_b.state.current_weights

                    dominates = True
                    if val_a < val_b: dominates = False
                    if pen_a > pen_b: dominates = False

                    for w_a, w_b in zip(weights_a, weights_b):
                        if w_a > w_b:
                            dominates = False
                            break

                    if dominates:
                        # Tie breaking to avoid mutual destruction
                        # if exactly equal, arbitrarily discard B (higher index)
                        if val_a == val_b and pen_a == pen_b and weights_a == weights_b:
                            if i < j:
                                keep[j] = False
                        else:
                            keep[j] = False

            for i, (path, _) in enumerate(simulations):
                if keep[i]:
                    pruned_paths.append(path)

        return pruned_paths
