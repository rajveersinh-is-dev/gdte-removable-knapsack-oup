"""
Exact Dantzig Verifier (Scalar)

Provides exact rational arithmetic implementations for Dantzig bounds.
"""

from fractions import Fraction
from typing import List
from src.exact_models import ExactItem

def compute_exact_scalar_dantzig_bound(items: List[ExactItem], capacity: Fraction) -> Fraction:
    """
    Computes the exact continuous/fractional knapsack upper bound using rational arithmetic.
    Items are sorted by value/weight density descending.
    """
    # Filter out zero weight items for density calculation
    valid_items = []
    for item in items:
        if item.weight > Fraction(0):
            valid_items.append(item)
        elif item.value > Fraction(0):
            # Zero weight with positive value means infinite density
            # In a real knapsack, you'd take all of them. But typically weights > 0.
            valid_items.append(item)

    # Sort items by value density descending
    def density(it: ExactItem) -> Fraction:
        if it.weight == Fraction(0):
            return Fraction(10**20)
        return it.value / it.weight

    sorted_items = sorted(valid_items, key=density, reverse=True)

    bound_value = Fraction(0)
    rem_cap = capacity

    for it in sorted_items:
        if it.weight <= rem_cap:
            rem_cap -= it.weight
            bound_value += it.value
        else:
            if it.weight > Fraction(0):
                bound_value += it.value * (rem_cap / it.weight)
            break

    return bound_value
