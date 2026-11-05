"""
Tests for Exact Dantzig Verifier (Multi-dimensional Vector)
"""

from fractions import Fraction
from src.vector_exact_models import ExactVectorItem
from src.vector_exact_dantzig_verifier import compute_exact_multidimensional_dantzig_bound


def test_vector_dantzig_empty_items():
    bound = compute_exact_multidimensional_dantzig_bound([], [Fraction(10), Fraction(10)])
    assert bound == Fraction(0)


def test_vector_dantzig_zero_capacity():
    items = [
        ExactVectorItem(1, [Fraction(2), Fraction(3)], Fraction(10)),
        ExactVectorItem(2, [Fraction(3), Fraction(4)], Fraction(12))
    ]
    bound = compute_exact_multidimensional_dantzig_bound(items, [Fraction(0), Fraction(10)])
    assert bound == Fraction(0)


def test_vector_dantzig_bounds_exact_computation():
    # Dimension 1 bounds calculation:
    # Item 1: W1=2, V=10 (D1=5)
    # Item 2: W1=3, V=12 (D1=4)
    # Capacity 4: Takes all of Item 1 (W1=2, V=10). Remaining Cap1=2.
    # Takes 2/3 of Item 2 (W1=3, V=12), value = 12 * (2/3) = 8.
    # Dim 1 bound = 18.

    # Dimension 2 bounds calculation:
    # Item 1: W2=4, V=10 (D2=2.5)
    # Item 2: W2=2, V=12 (D2=6)
    # Capacity 5: Takes all of Item 2 (W2=2, V=12). Remaining Cap2=3.
    # Takes 3/4 of Item 1 (W2=4, V=10), value = 10 * (3/4) = 7.5 = 15/2.
    # Dim 2 bound = 12 + 15/2 = 39/2 = 19.5

    # Minimum of 18 and 19.5 is 18.
    items = [
        ExactVectorItem(1, [Fraction(2), Fraction(4)], Fraction(10)),
        ExactVectorItem(2, [Fraction(3), Fraction(2)], Fraction(12))
    ]

    bound = compute_exact_multidimensional_dantzig_bound(items, [Fraction(4), Fraction(5)])
    assert bound == Fraction(18)


def test_vector_dantzig_1d_equivalence():
    # With identical dimensions, it should match the 1D case exactly
    items = [
        ExactVectorItem(1, [Fraction(2), Fraction(2)], Fraction(10)),
        ExactVectorItem(2, [Fraction(3), Fraction(3)], Fraction(12)),
        ExactVectorItem(3, [Fraction(5), Fraction(5)], Fraction(15))
    ]

    bound = compute_exact_multidimensional_dantzig_bound(items, [Fraction(4), Fraction(4)])
    assert bound == Fraction(18)
