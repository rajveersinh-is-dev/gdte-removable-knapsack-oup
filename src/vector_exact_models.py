"""
Exact vector models using rational arithmetic to avoid floating-point issues in higher dimensions.
"""

from dataclasses import dataclass
from fractions import Fraction
from typing import List, Tuple
from src.exact_gdte import get_exact_mu


@dataclass(frozen=True)
class ExactVectorItem:
    item_id: int
    weights: Tuple[Fraction, ...]
    value: Fraction

    def scalarized_cost(self, dual_prices: List[Fraction]) -> Fraction:
        return sum((w * p for w, p in zip(self.weights, dual_prices)), start=Fraction(0))

    def scalarized_density(self, dual_prices: List[Fraction]) -> Fraction:
        cost = self.scalarized_cost(dual_prices)
        if cost <= Fraction(0):
            return Fraction(10**20)  # large number
        return self.value / cost


@dataclass
class ExactVectorKnapsackState:
    capacities: List[Fraction]
    items: List[ExactVectorItem]
    cumulative_penalty: Fraction = Fraction(0)

    @property
    def current_weights(self) -> List[Fraction]:
        n_dims = len(self.capacities)
        if not self.items:
            return [Fraction(0)] * n_dims

        w_sum = [Fraction(0)] * n_dims
        for item in self.items:
            for j in range(n_dims):
                w_sum[j] += item.weights[j]
        return w_sum

    @property
    def current_gross_value(self) -> Fraction:
        return sum((item.value for item in self.items), start=Fraction(0))

    @property
    def net_value(self) -> Fraction:
        return self.current_gross_value - self.cumulative_penalty

    def is_valid(self) -> bool:
        w_sum = self.current_weights
        for j in range(len(self.capacities)):
            if w_sum[j] > self.capacities[j]:
                return False
        return True

def solve_exact_fractional_vector_knapsack_opt(
    items: List[ExactVectorItem],
    capacities: List[Fraction]
) -> Tuple[Fraction, List[Fraction], List[Tuple[ExactVectorItem, Fraction]]]:
    """
    Computes exact offline optimal solution for continuous / fractional vector knapsack.
    Uses the rational two-phase simplex algorithm.
    """
    from src.exact_simplex import solve_lp_exact

    n_dims = len(capacities)
    for cap in capacities:
        if cap <= Fraction(0):
            return Fraction(0), [Fraction(0)] * n_dims, []

    if not items:
        return Fraction(0), [Fraction(0)] * n_dims, []

    n_items = len(items)

    # Objective: Maximize sum v_i x_i
    c = [item.value for item in items]

    # Constraints:
    # 1. Capacity constraints: sum_{i} w_{ij} x_i <= C_j
    # 2. Bound constraints: x_i <= 1

    A_ub = []
    b_ub = []

    # Capacity constraints
    for j in range(n_dims):
        row = []
        for item in items:
            row.append(item.weights[j])
        A_ub.append(row)
        b_ub.append(capacities[j])

    # Bound constraints (x_i <= 1)
    for i in range(n_items):
        row = [Fraction(0)] * n_items
        row[i] = Fraction(1)
        A_ub.append(row)
        b_ub.append(Fraction(1))

    x, max_val, dual_prices = solve_lp_exact(c, A_ub, b_ub)

    if x is None:
        return Fraction(0), [Fraction(0)] * n_dims, []

    # Dual prices for the first n_dims constraints are what we need
    shadow_prices = dual_prices[:n_dims]

    packed_items = []
    for i, item in enumerate(items):
        if x[i] > Fraction(0):
            packed_items.append((item, x[i]))

    # max_val from simplex can be None type-wise but not if x is not None
    # Just to be safe for typing
    val = max_val if max_val is not None else Fraction(0)

    return val, shadow_prices, packed_items
