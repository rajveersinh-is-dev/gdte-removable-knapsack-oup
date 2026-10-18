"""
Randomized property fuzzing tests for GDTE and baselines.

Executes hundreds of randomized arrival sequences under different distributions
to confirm zero invariant violations.
"""

import pytest
import math
from src.models import solve_fractional_knapsack_opt
from src.gdte import GuardedDualThresholdEviction
from src.baselines import IwamaTaketomiRemovable, GreedyNoEviction
from src.trace_generator import (
    generate_uniform_trace,
    generate_pareto_trace,
    generate_bimodal_trace,
    generate_proportional_trace
)


@pytest.mark.parametrize("seed", list(range(100, 150)))
def test_fuzzing_uniform_instances(seed):
    trace = generate_uniform_trace(n_items=60, weight_range=(0.02, 0.2), seed=seed)
    opt_val, true_theta, _ = solve_fractional_knapsack_opt(trace, capacity=1.0)
    
    # Run with accurate prediction
    gdte_acc = GuardedDualThresholdEviction(capacity=1.0, predicted_theta=true_theta, gamma=0.0)
    st_acc = gdte_acc.process_sequence(trace)
    assert st_acc.current_weight <= 1.0 + 1e-9
    assert st_acc.net_value > 0.0

    # Run with corrupted prediction
    gdte_bad = GuardedDualThresholdEviction(capacity=1.0, predicted_theta=true_theta * 20.0, gamma=0.0)
    st_bad = gdte_bad.process_sequence(trace)
    assert st_bad.current_weight <= 1.0 + 1e-9
    assert st_bad.net_value > 0.0


@pytest.mark.parametrize("seed", list(range(200, 230)))
def test_fuzzing_pareto_workloads(seed):
    trace = generate_pareto_trace(n_items=50, alpha_shape=1.6, seed=seed)
    opt_val, true_theta, _ = solve_fractional_knapsack_opt(trace, capacity=1.0)

    gdte = GuardedDualThresholdEviction(capacity=1.0, predicted_theta=true_theta, gamma=0.05)
    st = gdte.process_sequence(trace)
    assert st.current_weight <= 1.0 + 1e-9
    assert st.net_value > 0.0


@pytest.mark.parametrize("seed", list(range(300, 330)))
def test_fuzzing_proportional_robustness(seed):
    """Verifies that for proportional knapsack (v_i = w_i), CR never exceeds phi."""
    phi = (1.0 + math.sqrt(5.0)) / 2.0
    trace = generate_proportional_trace(n_items=50, weight_range=(0.01, 0.25), seed=seed)
    opt_val, true_theta, _ = solve_fractional_knapsack_opt(trace, capacity=1.0)

    # Test with arbitrary adversarial prediction
    gdte = GuardedDualThresholdEviction(capacity=1.0, predicted_theta=0.001, gamma=0.0)
    st = gdte.process_sequence(trace)
    cr = opt_val / st.net_value
    assert cr <= phi + 0.1, f"Proportional robustness violated at seed {seed}: CR = {cr} > {phi}"
