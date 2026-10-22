"""
Tests for Exact Arithmetic Models and Exact GDTE algorithm.
"""

import pytest
from fractions import Fraction
from src.exact_models import ExactItem, solve_exact_fractional_knapsack_opt
from src.exact_gdte import ExactGuardedDualThresholdEviction


def test_exact_fractional_opt():
    i1 = ExactItem(1, Fraction(1, 2), Fraction(2, 1))  # rho = 4
    i2 = ExactItem(2, Fraction(3, 4), Fraction(3, 2))  # rho = 2
    i3 = ExactItem(3, Fraction(1, 4), Fraction(1, 4))  # rho = 1

    capacity = Fraction(1, 1)
    # Packs i1 fully (weight 1/2, val 2)
    # Packs i2 fractionally (needs 1/2, so 2/3 of i2 -> val = 1)
    # Total val = 3. Clearing density = 2
    val, den, packed = solve_exact_fractional_knapsack_opt([i1, i2, i3], capacity)

    assert val == Fraction(3, 1)
    assert den == Fraction(2, 1)


def test_exact_gdte_capacity():
    gdte = ExactGuardedDualThresholdEviction(capacity=Fraction(1, 1))
    gdte.process_item(ExactItem(1, Fraction(3, 4), Fraction(1, 1)))
    gdte.process_item(ExactItem(2, Fraction(3, 4), Fraction(10, 1)))  # Evicts 1

    assert len(gdte.state.items) == 1
    assert gdte.state.items[0].item_id == 2
    assert gdte.state.current_weight == Fraction(3, 4)
    assert gdte.state.current_weight <= Fraction(1, 1)


def test_exact_gdte_penalty():
    gamma = Fraction(2, 10)
    gdte = ExactGuardedDualThresholdEviction(capacity=Fraction(1, 1), gamma=gamma)

    # Fill exactly
    gdte.process_item(ExactItem(1, Fraction(1, 1), Fraction(1, 1)))
    assert gdte.state.current_gross_value == Fraction(1, 1)

    # New item density is much higher, force eviction
    # mu(0.2) + 0.2 approx 1.62 + 0.2 = 1.82. Value 3 > 1.82
    gdte.process_item(ExactItem(2, Fraction(1, 1), Fraction(3, 1)))

    assert len(gdte.state.items) == 1
    assert gdte.state.items[0].item_id == 2

    # Gross is 3, penalty is 0.2 * 1 = 0.2
    assert gdte.state.current_gross_value == Fraction(3, 1)
    assert gdte.state.cumulative_penalty == Fraction(2, 10)
    assert gdte.state.net_value == Fraction(28, 10)  # 2.8
