import pytest
from fractions import Fraction
from src.vector_exact_models import ExactVectorItem
from src.vector_dantzig_verifier import compute_multidimensional_dantzig_bound
from src.branch_and_bound import solve_bb_exact_vector
import numpy as np

def test_dantzig_empty_items():
    caps = [Fraction(10), Fraction(10)]
    bound = compute_multidimensional_dantzig_bound([], caps)
    assert bound == Fraction(0)

def test_dantzig_zero_capacities():
    items = [
        ExactVectorItem(1, [Fraction(1), Fraction(2)], Fraction(10))
    ]
    caps = [Fraction(0), Fraction(0)]
    bound = compute_multidimensional_dantzig_bound(items, caps)
    assert bound == Fraction(0)

def test_dantzig_zero_weight_dimension():
    items = [
        ExactVectorItem(1, [Fraction(0), Fraction(5)], Fraction(10)),
        ExactVectorItem(2, [Fraction(5), Fraction(0)], Fraction(10))
    ]
    caps = [Fraction(5), Fraction(5)]
    bound = compute_multidimensional_dantzig_bound(items, caps)
    # Dim 0: item 1 is free (val 10), item 2 fits (val 10) -> bound 20
    # Dim 1: item 2 is free (val 10), item 1 fits (val 10) -> bound 20
    assert bound == Fraction(20)

def test_dantzig_bounds_exact_bb():
    items = [
        ExactVectorItem(1, [Fraction(2), Fraction(3)], Fraction(10)),
        ExactVectorItem(2, [Fraction(4), Fraction(1)], Fraction(15)),
        ExactVectorItem(3, [Fraction(1), Fraction(5)], Fraction(8))
    ]
    caps = [Fraction(5), Fraction(5)]

    bb_val = solve_bb_exact_vector(items, caps)
    dantzig_bound = compute_multidimensional_dantzig_bound(items, caps)

    assert dantzig_bound >= bb_val

def test_dantzig_1d_equivalence():
    items = [
        ExactVectorItem(1, [Fraction(2)], Fraction(10)),
        ExactVectorItem(2, [Fraction(4)], Fraction(15)),
        ExactVectorItem(3, [Fraction(1)], Fraction(8))
    ]
    caps = [Fraction(5)]

    # 1D fractional knapsack optimal:
    # Item 3: val 8, w 1, density 8 -> takes 1 cap, val 8
    # Item 1: val 10, w 2, density 5 -> takes 2 cap, val 10
    # Item 2: val 15, w 4, density 3.75 -> takes rem 2 cap, val 15 * 2/4 = 7.5
    # Total = 8 + 10 + 7.5 = 25.5 = 51/2
    expected_val = Fraction(51, 2)
    dantzig_bound = compute_multidimensional_dantzig_bound(items, caps)

    assert dantzig_bound == expected_val
