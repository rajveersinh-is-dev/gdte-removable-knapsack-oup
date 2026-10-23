"""
Randomized property fuzzing for vector knapsack algorithms.
Verifies multi-dimensional capacity constraints are never violated.
"""

import pytest
import numpy as np
from src.vector_models import solve_fractional_vector_knapsack_opt
from src.vector_gdte import VectorGuardedDualThresholdEviction
from src.vector_trace_generator import generate_vector_uniform_trace, generate_vector_bimodal_trace

@pytest.mark.parametrize("seed", list(range(100, 115)))
def test_fuzzing_vector_uniform(seed):
    trace = generate_vector_uniform_trace(n_items=30, n_dims=3, seed=seed)
    caps = np.array([1.0, 1.0, 1.0])

    val, duals, _ = solve_fractional_vector_knapsack_opt(trace, caps)

    # Run GDTE
    gdte = VectorGuardedDualThresholdEviction(caps, duals, gamma=0.0)
    st = gdte.process_sequence(trace)

    assert np.all(st.current_weights <= caps + 1e-9)
    assert st.net_value >= 0.0

@pytest.mark.parametrize("seed", list(range(200, 215)))
def test_fuzzing_vector_bimodal(seed):
    trace = generate_vector_bimodal_trace(n_items=40, n_dims=2, seed=seed)
    caps = np.array([1.0, 1.0])

    val, duals, _ = solve_fractional_vector_knapsack_opt(trace, caps)

    gdte = VectorGuardedDualThresholdEviction(caps, duals, gamma=0.1)
    st = gdte.process_sequence(trace)

    assert np.all(st.current_weights <= caps + 1e-9)
    assert st.net_value >= 0.0
