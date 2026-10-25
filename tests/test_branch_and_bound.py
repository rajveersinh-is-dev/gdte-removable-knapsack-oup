"""
Unit tests and property tests for exact branch-and-bound knapsack solvers.
"""

import pytest
from fractions import Fraction
import math
from src.exact_models import ExactItem, solve_exact_fractional_knapsack_opt
from src.vector_exact_models import ExactVectorItem, solve_exact_fractional_vector_knapsack_opt
from src.branch_and_bound import solve_bb_exact_scalar, solve_bb_exact_vector
from src.models import Item, solve_exact_discrete_knapsack_opt


def test_bb_exact_scalar_basic():
    # Simple discrete knapsack instance
    # Capacity = 10
    # Items: (w=5, v=10), (w=4, v=4), (w=6, v=7), (w=3, v=3)
    items = [
        ExactItem(1, Fraction(5), Fraction(10)),
        ExactItem(2, Fraction(4), Fraction(4)),
        ExactItem(3, Fraction(6), Fraction(7)),
        ExactItem(4, Fraction(3), Fraction(3)),
    ]
    capacity = Fraction(10)

    # Best discrete is items 1, 2 (w=9, v=14) or items 1, 4 (w=8, v=13). Max = 14
    opt_val = solve_bb_exact_scalar(items, capacity)
    assert opt_val == Fraction(14)

    # Fractional opt should be items 1 (w=5, v=10) + item 3 (w=5/6 * 6 = 5, v=5/6 * 7 = 35/6 = 5.833) = 15.833
    frac_val, _, _ = solve_exact_fractional_knapsack_opt(items, capacity)
    assert opt_val <= frac_val


def test_bb_exact_scalar_vs_dp():
    # Compare against the integer scaled DP solver
    items_float = [
        Item(1, 0.4, 2.0),
        Item(2, 0.5, 4.0),
        Item(3, 0.3, 1.0),
    ]
    capacity_float = 1.0

    dp_val = solve_exact_discrete_knapsack_opt(items_float, capacity_float, scale_factor=100)

    items_exact = [
        ExactItem(1, Fraction("0.4"), Fraction("2.0")),
        ExactItem(2, Fraction("0.5"), Fraction("4.0")),
        ExactItem(3, Fraction("0.3"), Fraction("1.0")),
    ]
    capacity_exact = Fraction("1.0")

    bb_val = solve_bb_exact_scalar(items_exact, capacity_exact)

    assert float(bb_val) == dp_val


def test_bb_exact_vector_basic():
    # Capacity = [10, 10]
    # Items:
    # 1: w=[5, 2], v=10
    # 2: w=[2, 5], v=10
    # 3: w=[8, 8], v=15
    items = [
        ExactVectorItem(1, [Fraction(5), Fraction(2)], Fraction(10)),
        ExactVectorItem(2, [Fraction(2), Fraction(5)], Fraction(10)),
        ExactVectorItem(3, [Fraction(8), Fraction(8)], Fraction(15)),
    ]
    caps = [Fraction(10), Fraction(10)]

    # 1+2 = w=[7,7], v=20
    # 3 = w=[8,8], v=15
    opt_val = solve_bb_exact_vector(items, caps)
    assert opt_val == Fraction(20)

    frac_val, _, _ = solve_exact_fractional_vector_knapsack_opt(items, caps)
    assert opt_val <= frac_val


def test_bb_exact_vector_property():
    # Property: Discrete Vector Knapsack Value <= Fractional Vector Knapsack Value
    items = [
        ExactVectorItem(1, [Fraction(1, 10), Fraction(4, 10)], Fraction(5)),
        ExactVectorItem(2, [Fraction(3, 10), Fraction(2, 10)], Fraction(4)),
        ExactVectorItem(3, [Fraction(2, 10), Fraction(3, 10)], Fraction(3)),
        ExactVectorItem(4, [Fraction(5, 10), Fraction(1, 10)], Fraction(6)),
    ]
    caps = [Fraction(1), Fraction(1)]

    bb_val = solve_bb_exact_vector(items, caps)
    frac_val, _, _ = solve_exact_fractional_vector_knapsack_opt(items, caps)

    assert bb_val <= frac_val
