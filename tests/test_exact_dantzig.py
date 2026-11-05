"""
Tests for Exact Dantzig Verifier (Scalar)
"""

from fractions import Fraction
from src.exact_models import ExactItem
from src.exact_dantzig_verifier import compute_exact_scalar_dantzig_bound


def test_dantzig_empty_items():
    bound = compute_exact_scalar_dantzig_bound([], Fraction(10))
    assert bound == Fraction(0)


def test_dantzig_zero_capacity():
    items = [
        ExactItem(1, Fraction(2), Fraction(10)),
        ExactItem(2, Fraction(3), Fraction(12))
    ]
    bound = compute_exact_scalar_dantzig_bound(items, Fraction(0))
    assert bound == Fraction(0)


def test_dantzig_exact_computation():
    # Item 1: W=2, V=10, D=5
    # Item 2: W=3, V=12, D=4
    # Item 3: W=5, V=15, D=3
    items = [
        ExactItem(1, Fraction(2), Fraction(10)),
        ExactItem(2, Fraction(3), Fraction(12)),
        ExactItem(3, Fraction(5), Fraction(15))
    ]

    # Capacity 4:
    # Take Item 1 completely (W=2, V=10), remaining capacity = 2
    # Take 2/3 of Item 2 (W=3, V=12), value = 12 * (2/3) = 8
    # Total bound = 18
    bound = compute_exact_scalar_dantzig_bound(items, Fraction(4))
    assert bound == Fraction(18)


def test_dantzig_fractional_split():
    # Item 1: W=3, V=3, D=1
    # Item 2: W=3, V=3, D=1
    # Capacity 4
    # Should take Item 1 (V=3), then 1/3 of Item 2 (V=1) = 4
    items = [
        ExactItem(1, Fraction(3), Fraction(3)),
        ExactItem(2, Fraction(3), Fraction(3))
    ]
    bound = compute_exact_scalar_dantzig_bound(items, Fraction(4))
    assert bound == Fraction(4)

def test_dantzig_zero_weight_item():
    items = [
        ExactItem(1, Fraction(0), Fraction(10)), # Zero weight, positive value (infinite density)
        ExactItem(2, Fraction(2), Fraction(4)),
    ]
    bound = compute_exact_scalar_dantzig_bound(items, Fraction(1))
    # Should take item 1 (value 10), then 1/2 of item 2 (value 2) => total 12
    assert bound == Fraction(12)
