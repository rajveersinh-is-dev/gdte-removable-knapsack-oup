"""
Vector models for multidimensional online knapsack research.
"""

from dataclasses import dataclass
from typing import List, Tuple, Optional
import numpy as np
from scipy.optimize import linprog


@dataclass(frozen=True)
class VectorItem:
    """Represents a discrete item in the multidimensional knapsack problem."""
    item_id: int
    weights: np.ndarray
    value: float

    def scalarized_density(self, dual_prices: np.ndarray) -> float:
        """Returns the scalarized value density rho = value / (weights dot dual_prices)."""
        cost = np.dot(self.weights, dual_prices)
        if cost <= 0.0:
            return float('inf') if self.value > 0 else 0.0
        return self.value / cost


@dataclass
class VectorKnapsackState:
    """Tracks the dynamic operational state of the multidimensional knapsack."""
    capacities: np.ndarray
    items: List[VectorItem]
    cumulative_penalty: float = 0.0

    @property
    def current_weights(self) -> np.ndarray:
        if not self.items:
            return np.zeros_like(self.capacities)
        return sum(item.weights for item in self.items)

    @property
    def current_gross_value(self) -> float:
        return sum(item.value for item in self.items)

    @property
    def net_value(self) -> float:
        return self.current_gross_value - self.cumulative_penalty

    @property
    def remaining_capacities(self) -> np.ndarray:
        return np.maximum(0.0, self.capacities - self.current_weights)


def solve_fractional_vector_knapsack_opt(
    items: List[VectorItem],
    capacities: np.ndarray
) -> Tuple[float, np.ndarray, List[Tuple[VectorItem, float]]]:
    """
    Computes the exact offline optimal solution for the continuous / fractional multidimensional knapsack.

    Returns:
        total_value: The maximum achievable fractional value.
        dual_prices: The dual prices (shadow prices) for each capacity constraint.
        packed_items: List of tuples (VectorItem, fraction_packed).
    """
    if not items or np.any(capacities <= 0.0):
        return 0.0, np.zeros_like(capacities), []

    n_items = len(items)
    n_dims = len(capacities)

    # Objective: maximize sum(v_i * x_i) => minimize sum(-v_i * x_i)
    c = np.array([-item.value for item in items])

    # Constraints: sum(w_{ij} * x_i) <= C_j
    A_ub = np.zeros((n_dims, n_items))
    for i, item in enumerate(items):
        A_ub[:, i] = item.weights

    b_ub = capacities

    # Bounds: 0 <= x_i <= 1
    bounds = [(0, 1) for _ in range(n_items)]

    # Use highs method to get duals reliably
    res = linprog(c, A_ub=A_ub, b_ub=b_ub, bounds=bounds, method='highs')

    if not res.success:
        return 0.0, np.zeros_like(capacities), []

    total_value = -res.fun

    # Dual prices associated with inequality constraints A_ub * x <= b_ub
    # In scipy highs, these are in res.ineqlin.marginals
    dual_prices = np.abs(res.ineqlin.marginals) if hasattr(res, 'ineqlin') and hasattr(res.ineqlin, 'marginals') else np.zeros_like(capacities)

    packed_items = []
    for i, item in enumerate(items):
        frac = float(res.x[i])
        if frac > 1e-9:
            packed_items.append((item, frac))

    return float(total_value), dual_prices, packed_items
