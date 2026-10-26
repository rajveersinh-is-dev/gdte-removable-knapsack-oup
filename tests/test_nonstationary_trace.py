import pytest
from src.nonstationary_trace_generator import generate_phased_trace, generate_smooth_drifting_trace

def test_generate_phased_trace():
    trace = generate_phased_trace(
        n_items_per_phase=[10, 20],
        density_ranges_per_phase=[(1.0, 2.0), (10.0, 20.0)],
        weight_range=(0.1, 0.2),
        seed=42
    )
    assert len(trace) == 30

    # Phase 1 items
    for item in trace[:10]:
        assert 1.0 <= item.density <= 2.0
        assert 0.1 <= item.weight <= 0.2

    # Phase 2 items
    for item in trace[10:]:
        assert 10.0 <= item.density <= 20.0
        assert 0.1 <= item.weight <= 0.2

def test_generate_smooth_drifting_trace():
    trace = generate_smooth_drifting_trace(
        n_items=50,
        base_density_mean=5.0,
        density_drift_amplitude=2.0,
        drift_period=20,
        seed=1
    )
    assert len(trace) == 50
    # Values should all be positive
    for item in trace:
        assert item.density > 0
        assert item.weight > 0
