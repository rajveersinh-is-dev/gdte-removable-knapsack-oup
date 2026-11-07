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
from src.pareto_frontier_engine import extract_pareto_frontier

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
            candidates = []
            for path in path_group:
                gdte = self._simulate_path(path)
                # The format expected by pareto engine: (Object, net_value, penalty, weights)
                candidates.append((
                    path,
                    gdte.state.net_value,
                    gdte.state.cumulative_penalty,
                    gdte.state.current_weights
                ))

            # Find pareto frontier within this multi-set group using the optimized engine
            frontier = extract_pareto_frontier(candidates)

            for f in frontier:
                pruned_paths.append(f[0])

        return pruned_paths
