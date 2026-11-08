"""
Automated unit tests for scalar and vector periodic drift trace generation.
"""

from src.nonstationary_trace_generator import generate_periodic_drift_trace
from src.vector_nonstationary_trace_generator import generate_vector_periodic_drift_trace

def test_periodic_drift_trace():
    n_items = 150
    base_density = 10.0
    drift_amplitude = 5.0

    trace_sin = generate_periodic_drift_trace(
        n_items=n_items,
        base_density=base_density,
        drift_amplitude=drift_amplitude,
        drift_type="sinusoidal"
    )

    trace_saw = generate_periodic_drift_trace(
        n_items=n_items,
        base_density=base_density,
        drift_amplitude=drift_amplitude,
        drift_type="saw-tooth"
    )

    assert len(trace_sin) == n_items
    assert len(trace_saw) == n_items

    # Assert item values are bounded broadly
    for item in trace_sin:
        density = item.value / item.weight
        # Expected max density logic: base (10) + amp (5) + uniform_noise (1)
        assert density <= 16.0
        assert density > 0.0

def test_vector_periodic_drift_trace():
    n_items = 100
    n_dims = 3
    base_density = 15.0
    drift_amplitude = 10.0

    trace_sin = generate_vector_periodic_drift_trace(
        n_items=n_items,
        base_density=base_density,
        drift_amplitude=drift_amplitude,
        drift_type="sinusoidal",
        n_dims=n_dims
    )

    assert len(trace_sin) == n_items

    for item in trace_sin:
        assert len(item.weights) == n_dims
        assert item.value > 0.0
