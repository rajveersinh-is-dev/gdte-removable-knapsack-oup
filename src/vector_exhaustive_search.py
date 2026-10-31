"""
Exhaustive Enumeration Search Subsystem.

This module provides utilities to systematically generate all combinations
of discrete multi-dimensional vector knapsack states to find exact worst-case
competitive ratios and map degenerate instances.
"""

from fractions import Fraction
from typing import List, Iterator, Tuple
import itertools
from src.vector_exact_models import ExactVectorItem, solve_exact_fractional_vector_knapsack_opt
from src.vector_exact_gdte import ExactVectorGuardedDualThresholdEviction

class VectorExhaustiveSearch:
    def __init__(self, n_dims: int, capacities: List[Fraction]):
        self.n_dims = n_dims
        self.capacities = capacities

    def generate_all_states(self, max_items: int) -> Iterator[List[ExactVectorItem]]:
        """
        Yields all combinations of small discrete items to map the state space.
        Uses a fixed set of weights and values.
        """
        # Possible small weights: 0.1, 0.5 (represented as fractions)
        possible_weights = [Fraction(1, 10), Fraction(1, 2)]
        possible_values = [Fraction(1, 2), Fraction(1), Fraction(2)]

        # Generate all possible individual items
        all_possible_items = []
        item_id_counter = 1

        # Combinations of weights for n_dims
        weight_combinations = list(itertools.product(possible_weights, repeat=self.n_dims))

        for w_comb in weight_combinations:
            for v in possible_values:
                all_possible_items.append(ExactVectorItem(item_id_counter, list(w_comb), v))
                item_id_counter += 1

        # Yield all possible subsets of items up to max_items length
        for length in range(1, max_items + 1):
            for subset in itertools.combinations_with_replacement(all_possible_items, length):
                # Assign unique IDs to the generated sequence
                sequence = []
                for i, it in enumerate(subset):
                    sequence.append(ExactVectorItem(i + 1, it.weights, it.value))
                yield sequence

    def find_worst_case_cr(self, max_items: int = 3, gamma: Fraction = Fraction(0)) -> Tuple[Fraction, List[ExactVectorItem]]:
        """
        Iterates over states using exact fractional solver and exact GDTE
        to find the absolute worst-case competitive ratio sequence.
        """
        worst_cr = Fraction(0)
        worst_sequence = []

        for sequence in self.generate_all_states(max_items):
            # Compute offline optimal
            opt_val, true_duals, _ = solve_exact_fractional_vector_knapsack_opt(sequence, self.capacities)

            if opt_val == Fraction(0):
                continue

            # Create adversarial predictions (overestimate to force worst case)
            pred_duals = [d * Fraction(100) + Fraction(1) for d in true_duals]

            # Run Exact Vector GDTE
            gdte = ExactVectorGuardedDualThresholdEviction(self.capacities, pred_duals, gamma=gamma)
            state = gdte.process_sequence(sequence)

            alg_val = state.net_value
            if alg_val <= Fraction(0):
                # If algorithm gets nothing, CR is infinite. We just treat it as a very large number for finite instances
                alg_val = Fraction(1, 10**6)

            cr = opt_val / alg_val
            if cr > worst_cr:
                worst_cr = cr
                worst_sequence = sequence

        return worst_cr, worst_sequence
