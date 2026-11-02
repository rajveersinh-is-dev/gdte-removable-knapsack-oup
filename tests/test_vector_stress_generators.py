"""
Unit tests for float continuous vector stress generators.
"""

import numpy as np
from src.vector_stress_generators import (
    generate_hyperplane_boundary_trace,
    generate_epsilon_overflow_trace,
    generate_orthogonal_locking_trace,
    generate_cyclic_eviction_trace
)


def test_hyperplane_boundary_trace_generation():
    trace = generate_hyperplane_boundary_trace(n_dims=2, capacity=1.0, n_items=10)
    assert len(trace) == 11 # 10 items + 1 overflow item
    assert trace[-1].weights[0] < 1e-14

    total_w = sum(it.weights[0] for it in trace[:10])
    assert np.isclose(total_w, 1.0)


def test_epsilon_overflow_trace_generation():
    trace = generate_epsilon_overflow_trace(n_dims=2, capacity=1.0)
    assert len(trace) == 3

    total_w = sum(it.weights[0] for it in trace)
    assert total_w > 1.0


def test_orthogonal_locking_trace_generation():
    n_dims = 3
    trace = generate_orthogonal_locking_trace(n_dims=n_dims, capacity=1.0)
    assert len(trace) == n_dims + 1

    # First n_dims items should be heavy in exactly one dimension
    for i in range(n_dims):
        assert trace[i].weights[i] > 0.9


def test_cyclic_eviction_trace_generation():
    trace = generate_cyclic_eviction_trace(n_dims=2, capacity=1.0, n_cycles=3)
    assert len(trace) == 6 # 3 cycles * 2 items per cycle
