"""
Exact Dantzig Verifier (Multi-dimensional Vector)

Provides exact rational arithmetic implementations for multi-dimensional Dantzig bounds.
"""

from fractions import Fraction
from typing import List
from src.vector_exact_models import ExactVectorItem
from src.exact_models import ExactItem
from src.exact_dantzig_verifier import compute_exact_scalar_dantzig_bound


def compute_exact_multidimensional_dantzig_bound(items: List[ExactVectorItem], capacities: List[Fraction]) -> Fraction:
    """
    Computes a conservative upper bound for multi-dimensional continuous knapsack
    by calculating the independent 1D Dantzig bounds for each dimension using
    exact rational arithmetic and taking their minimum.
    """
    if not items or not capacities:
        return Fraction(0)

    n_dims = len(capacities)
    min_bound = None

    for d in range(n_dims):
        # Convert ExactVectorItem to 1D ExactItem for this dimension
        dim_items = []
        for item in items:
            dim_items.append(ExactItem(item_id=item.item_id, weight=item.weights[d], value=item.value))

        dim_cap = capacities[d]

        # If any capacity is 0 or less, the bound must be 0 (unless we have zero-weight items,
        # but even then, a bound of 0 on capacity restricts positive-weight items).
        if dim_cap <= Fraction(0):
            # Evaluate zero-weight items if needed, but for bound purposes we assume 0
            # Let the scalar compute it
            pass

        bound = compute_exact_scalar_dantzig_bound(dim_items, dim_cap)

        if min_bound is None or bound < min_bound:
            min_bound = bound

    if min_bound is None:
        return Fraction(0)

    return min_bound
