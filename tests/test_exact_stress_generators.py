"""
Unit tests for exact rational stress trace generators.
"""

from fractions import Fraction
from src.exact_stress_generators import (
    generate_exact_hyperplane_boundary_trace,
    generate_exact_epsilon_overflow_trace,
    generate_exact_orthogonal_locking_trace
)


def test_exact_hyperplane_boundary_trace():
    trace = generate_exact_hyperplane_boundary_trace(n_dims=2, capacity=Fraction(1), n_items=10)
    assert len(trace) == 11

    # First 10 items should sum exactly to capacity
    sum_w0 = sum(it.weights[0] for it in trace[:10])
    assert sum_w0 == Fraction(1)


def test_exact_epsilon_overflow_trace():
    trace = generate_exact_epsilon_overflow_trace(n_dims=2, capacity=Fraction(1))
    assert len(trace) == 3

    # Sum of all three items should be strictly greater than capacity
    sum_w0 = sum(it.weights[0] for it in trace)
    assert sum_w0 > Fraction(1)


def test_exact_orthogonal_locking_trace():
    n_dims = 3
    trace = generate_exact_orthogonal_locking_trace(n_dims=n_dims, capacity=Fraction(1))
    assert len(trace) == n_dims + 1

    # First item should be heavy in dimension 0
    assert trace[0].weights[0] > Fraction(9, 10)
    assert trace[0].weights[1] == Fraction(1, 100)
