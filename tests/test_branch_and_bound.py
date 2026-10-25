import pytest
from fractions import Fraction
from src.vector_exact_models import ExactVectorItem
from src.branch_and_bound import solve_exact_discrete_knapsack_bb

def test_bb_small_exact_optimum():
    """Verify Exact Branch and Bound solves discrete knapsack to provable optimality."""
    items = [
        ExactVectorItem(1, [Fraction(1, 2)], Fraction(3)),  # density 6
        ExactVectorItem(2, [Fraction(2, 3)], Fraction(5)),  # density 7.5
        ExactVectorItem(3, [Fraction(1, 4)], Fraction(1))   # density 4
    ]
    capacities = [Fraction(1)]

    # Fractional opt could take item 2 completely, and 1/3 * 1/2 of item 1.
    # Discrete opt: Item 2 (w=2/3) + Item 3 (w=1/4).
    # Total weight = 2/3 + 1/4 = 8/12 + 3/12 = 11/12 <= 1.
    # Total value = 5 + 1 = 6.

    discrete_val, best_items = solve_exact_discrete_knapsack_bb(items, capacities)

    assert discrete_val == Fraction(6)
    assert len(best_items) == 2

def test_bb_multidimensional():
    """Verify exact B&B for multi-dimensional exact discrete knapsack."""
    items = [
        ExactVectorItem(1, [Fraction(1, 4), Fraction(3, 4)], Fraction(5)),
        ExactVectorItem(2, [Fraction(3, 4), Fraction(1, 4)], Fraction(5)),
        ExactVectorItem(3, [Fraction(1, 2), Fraction(1, 2)], Fraction(4))
    ]
    capacities = [Fraction(1), Fraction(1)]

    # Taking item 1 + item 2 = W: [1, 1], V: 10

    discrete_val, best_items = solve_exact_discrete_knapsack_bb(items, capacities)

    assert discrete_val == Fraction(10)
    assert len(best_items) == 2
