"""
Property-based testing for Exact Branch-and-Bound scalar algorithms.
"""

import pytest
from fractions import Fraction
from src.branch_and_bound import solve_bb_exact_scalar
from src.exact_models import ExactItem

import itertools

def exhaustive_exact_scalar_search(items: list[ExactItem], capacity: Fraction) -> Fraction:
    best_value = Fraction(0)

    # Generate all subsets
    for i in range(1, len(items) + 1):
        for subset in itertools.combinations(items, i):
            weight = sum(item.weight for item in subset)
            if weight <= capacity:
                val = sum(item.value for item in subset)
                if val > best_value:
                    best_value = val
    return best_value

def test_branch_and_bound_properties():
    # Construct a small combinatorial array
    items = [
        ExactItem(1, Fraction(2), Fraction(3)),
        ExactItem(2, Fraction(3), Fraction(4)),
        ExactItem(3, Fraction(4), Fraction(5)),
        ExactItem(4, Fraction(5), Fraction(8)),
        ExactItem(5, Fraction(9), Fraction(10))
    ]

    capacity = Fraction(10)

    bb_val = solve_bb_exact_scalar(items, capacity)
    exhaustive_val = exhaustive_exact_scalar_search(items, capacity)

    assert bb_val == exhaustive_val, f"Branch and bound {bb_val} != Exhaustive {exhaustive_val}"

def test_branch_and_bound_degenerate():
    # All items weight more than capacity
    items = [
        ExactItem(1, Fraction(10), Fraction(5)),
        ExactItem(2, Fraction(20), Fraction(10))
    ]
    capacity = Fraction(5)

    assert solve_bb_exact_scalar(items, capacity) == Fraction(0)

def test_branch_and_bound_exact_fractions():
    items = [
        ExactItem(1, Fraction(1, 3), Fraction(1, 2)),
        ExactItem(2, Fraction(1, 4), Fraction(1, 3)),
        ExactItem(3, Fraction(1, 5), Fraction(1, 4))
    ]
    capacity = Fraction(1, 2)

    bb_val = solve_bb_exact_scalar(items, capacity)
    exhaustive_val = exhaustive_exact_scalar_search(items, capacity)

    assert bb_val == exhaustive_val
