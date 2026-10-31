"""
Numerical Validation Framework for Float Accumulation.

Generates ill-conditioned numerical traces to map strict floating-point
accumulation rounding errors against exact rational solvers.
"""

from fractions import Fraction
from typing import List, Tuple
from src.models import Item
from src.exact_models import ExactItem
from src.baselines import GreedyNoEviction
from src.exact_baselines import ExactGreedyNoEviction

class NumericalValidator:
    def __init__(self, capacity: float = 1.0):
        self.capacity_float = capacity
        self.capacity_exact = Fraction(capacity)

    def generate_ill_conditioned_trace(self, n_micro_items: int) -> Tuple[List[Item], List[ExactItem]]:
        """
        Generates a trace with one large item and many micro-items that
        conceptually exceed capacity exactly by a tiny amount, testing
        the float accumulator's precision limit.
        """
        items_float = []
        items_exact = []

        # Base item taking up most of the capacity
        base_w = Fraction(1, 2) # 0.5
        items_float.append(Item(1, float(base_w), 1.0))
        items_exact.append(ExactItem(1, base_w, Fraction(1)))

        # Micro items
        # If we have N micro items, we make their total weight equal to 0.5 + epsilon
        # so that mathematically they should NOT fit together with the base item.
        # But in float64, they might fit due to rounding or epsilon padding.

        micro_weight_exact = Fraction(1, 2 * n_micro_items)
        epsilon_exact = Fraction(1, 10**14) # Very small epsilon

        # The last micro item carries the epsilon to break the boundary
        for i in range(n_micro_items - 1):
            items_float.append(Item(i + 2, float(micro_weight_exact), 1.0))
            items_exact.append(ExactItem(i + 2, micro_weight_exact, Fraction(1)))

        final_micro_exact = micro_weight_exact + epsilon_exact
        items_float.append(Item(n_micro_items + 1, float(final_micro_exact), 1.0))
        items_exact.append(ExactItem(n_micro_items + 1, final_micro_exact, Fraction(1)))

        return items_float, items_exact

    def compare_exact_vs_float(self, items_float: List[Item], items_exact: List[ExactItem]) -> bool:
        """
        Returns True if the float and exact solvers disagree on the number of accepted items.
        """
        alg_float = GreedyNoEviction(capacity=self.capacity_float)
        state_float = alg_float.process_sequence(items_float)

        alg_exact = ExactGreedyNoEviction(capacity=self.capacity_exact)
        state_exact = alg_exact.process_sequence(items_exact)

        # They disagree if they accept a different number of items
        return len(state_float.items) != len(state_exact.items)
