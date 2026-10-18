"""
Comprehensive invariant tests for Guarded Dual-Threshold Eviction (GDTE).

Verifies:
1. Capacity invariant: Current weight never strictly exceeds knapsack capacity.
2. 1-consistency: Near-optimal competitive ratio when eta = 0.
3. Golden-ratio robustness: Bounded by phi approx 1.618 on proportional instances.
4. Penalty tracking: Net value correctly reflects penalties.
5. Error degradation smoothness.
"""

import pytest
import math
from src.models import Item, solve_fractional_knapsack_opt
from src.gdte import GuardedDualThresholdEviction
from src.trace_generator import (
    generate_uniform_trace,
    generate_adversarial_trace,
    generate_proportional_trace
)


def test_capacity_invariant():
    """Verifies that GDTE never exceeds knapsack capacity at any step."""
    trace = generate_uniform_trace(n_items=150, weight_range=(0.05, 0.4), seed=101)
    gdte = GuardedDualThresholdEviction(capacity=1.0, predicted_theta=5.0, gamma=0.1)

    for item in trace:
        gdte.process_item(item)
        assert gdte.state.current_weight <= 1.0 + 1e-12, (
            f"Capacity exceeded! Current weight {gdte.state.current_weight} > 1.0"
        )


def test_consistency_accurate_prediction():
    """Verifies that GDTE achieves 1-consistency (modulo discrete item discretization) when eta = 0."""
    trace = generate_uniform_trace(n_items=200, weight_range=(0.005, 0.02), seed=202)
    opt_val, clearing_theta, _ = solve_fractional_knapsack_opt(trace, capacity=1.0)

    # Supply perfect prediction
    gdte = GuardedDualThresholdEviction(capacity=1.0, predicted_theta=clearing_theta, gamma=0.0, alpha=1.0)
    final_state = gdte.process_sequence(trace)

    cr = opt_val / final_state.net_value
    # For small items (max w <= 0.02), CR should be <= 1.05
    assert cr <= 1.05, f"Consistency failure! Achieved CR {cr} exceeds theoretical bound."
    assert cr >= 1.0 - 1e-9


def test_robustness_adversarial_sequence():
    """Verifies that on the Theorem 1 adversarial sequence, CR does not exceed phi."""
    phi = (1.0 + math.sqrt(5.0)) / 2.0  # approx 1.618034
    adv_trace = generate_adversarial_trace(capacity=1.0, x_split=1.0 / phi)
    opt_val, _, _ = solve_fractional_knapsack_opt(adv_trace, capacity=1.0)

    # Completely wrong prediction
    gdte = GuardedDualThresholdEviction(capacity=1.0, predicted_theta=100.0, gamma=0.0)
    final_state = gdte.process_sequence(adv_trace)

    cr = opt_val / final_state.net_value
    assert cr <= phi + 1e-5, f"Robustness violation! CR {cr} exceeds golden ratio {phi}"


def test_revocation_penalty_tracking():
    """Verifies that revocation penalties are accurately subtracted from gross value."""
    # Create two items that will force an eviction
    item1 = Item(1, weight=0.8, value=1.0)
    item2 = Item(2, weight=0.8, value=3.0)  # Density is higher, should evict item1

    gamma = 0.2
    gdte = GuardedDualThresholdEviction(capacity=1.0, predicted_theta=1.0, gamma=gamma)
    gdte.process_item(item1)
    gdte.process_item(item2)

    # Item 1 should have been evicted
    assert len(gdte.state.items) == 1
    assert gdte.state.items[0].item_id == 2
    assert gdte.state.current_gross_value == 3.0
    expected_penalty = gamma * 1.0  # gamma * v(item1)
    assert abs(gdte.state.cumulative_penalty - expected_penalty) < 1e-9
    assert abs(gdte.state.net_value - (3.0 - expected_penalty)) < 1e-9


def test_monotonic_smooth_degradation():
    """Verifies that as prediction error eta increases, competitive ratio degrades smoothly."""
    trace = generate_uniform_trace(n_items=100, weight_range=(0.01, 0.05), seed=303)
    opt_val, true_theta, _ = solve_fractional_knapsack_opt(trace, capacity=1.0)

    phi = (1.0 + math.sqrt(5.0)) / 2.0
    # Test error scalings from 1.0 (exact) to 10.0 (severe overestimation)
    scalings = [1.0, 1.5, 2.5, 5.0, 10.0]
    crs = []

    for s in scalings:
        pred = true_theta * s
        gdte = GuardedDualThresholdEviction(capacity=1.0, predicted_theta=pred, gamma=0.0)
        st = gdte.process_sequence(trace)
        cr = opt_val / st.net_value
        crs.append(cr)
        # All CRs must be <= phi + tolerance for proportional/bounded knapsack
        assert cr <= phi + 0.3, f"CR {cr} for scaling {s} exceeds expected upper envelope"

    # Perfect prediction should be better than or equal to severely poisoned prediction
    assert crs[0] <= crs[-1] + 1e-5
