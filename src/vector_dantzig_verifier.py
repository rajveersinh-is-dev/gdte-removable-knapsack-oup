"""
Multi-Dimensional Dantzig Verifier

Provides an independent verification subsystem for multi-dimensional fractional knapsack
using the Dantzig greedy upper bound. Computes the bound independently across each
orthogonal dimension and returns the tightest (minimum) bound.
"""

from typing import List, Optional
from fractions import Fraction
from src.vector_exact_models import ExactVectorItem

def compute_1d_dantzig_bound(items: List[ExactVectorItem], capacity: Fraction, dimension: int) -> Fraction:
    """
    Computes the 1D Dantzig bound for a specific dimension using exact rational arithmetic.
    """
    if capacity <= 0:
        return Fraction(0)

    # Sort items by value density in the specified dimension
    def dim_density(item: ExactVectorItem) -> Fraction:
        w = item.weights[dimension]
        if w == Fraction(0):
            return Fraction(10**20)  # Effectively infinite density if weight is 0
        return item.value / w

    sorted_items = sorted(items, key=dim_density, reverse=True)

    bound_value = Fraction(0)
    rem_cap = capacity

    for item in sorted_items:
        w = item.weights[dimension]
        if w <= rem_cap:
            rem_cap -= w
            bound_value += item.value
        else:
            if w > Fraction(0):
                bound_value += item.value * (rem_cap / w)
            break

    return bound_value

def compute_multidimensional_dantzig_bound(items: List[ExactVectorItem], capacities: List[Fraction]) -> Fraction:
    """
    Computes the Multi-Dimensional Dantzig greedy upper bound.
    It evaluates the 1D Dantzig bound for each orthogonal dimension independently
    and returns the minimum (tightest) bound across all dimensions.
    """
    if not items or not capacities:
        return Fraction(0)

    n_dims = len(capacities)
    min_bound: Optional[Fraction] = None

    for d in range(n_dims):
        bound = compute_1d_dantzig_bound(items, capacities[d], d)
        if min_bound is None or bound < min_bound:
            min_bound = bound

    return min_bound if min_bound is not None else Fraction(0)
