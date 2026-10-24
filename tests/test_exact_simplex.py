"""
Unit tests for the Exact Two-Phase Simplex algorithm.
"""

import pytest
from fractions import Fraction
from src.exact_simplex import solve_lp_exact

def test_simplex_simple_maximization():
    # Maximize 3x + 4y
    # st: x + 2y <= 14
    #     3x - y >= 0  => -3x + y <= 0
    #     x - y <= 2
    #     x, y >= 0

    c = [Fraction(3), Fraction(4)]

    A_ub = [
        [Fraction(1), Fraction(2)],
        [Fraction(-3), Fraction(1)],
        [Fraction(1), Fraction(-1)]
    ]

    b_ub = [Fraction(14), Fraction(0), Fraction(2)]

    x, max_val, duals = solve_lp_exact(c, A_ub, b_ub)

    # Optional: true optimal is x=6, y=4 -> val=34
    assert x[0] == Fraction(6)
    assert x[1] == Fraction(4)
    assert max_val == Fraction(34)

def test_simplex_infeasible():
    # Maximize x + y
    # st: x + y <= 1
    #     x + y >= 2  => -x - y <= -2

    c = [Fraction(1), Fraction(1)]
    A_ub = [
        [Fraction(1), Fraction(1)],
        [Fraction(-1), Fraction(-1)]
    ]
    b_ub = [Fraction(1), Fraction(-2)]

    x, max_val, duals = solve_lp_exact(c, A_ub, b_ub)

    assert x is None
    assert max_val is None
