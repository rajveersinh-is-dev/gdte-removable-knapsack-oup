import pytest
from src.models import Item
from src.gdte import GuardedDualThresholdEviction
from src.dynamic_gdte import ShadowEnsembleGDTE
from src.nonstationary_trace_generator import generate_phased_trace

def test_shadow_ensemble_adaptation():
    # Phase 1: low density, Phase 2: high density
    trace = generate_phased_trace(
        n_items_per_phase=[50, 50],
        density_ranges_per_phase=[(1.0, 2.0), (20.0, 40.0)],
        weight_range=(0.05, 0.1)
    )

    # Run Static GDTE with a bad prediction (stuck on Phase 1 density)
    static_gdte = GuardedDualThresholdEviction(capacity=1.0, predicted_theta=1.5, gamma=0.0)
    static_state = static_gdte.process_sequence(trace)

    # Run Adaptive GDTE
    dynamic_gdte = ShadowEnsembleGDTE(capacity=1.0, theta_candidates=[1.5, 10.0, 30.0], gamma=0.0)
    dynamic_state = dynamic_gdte.process_sequence(trace)

    # Check that Adaptive GDTE successfully adapted to the high-density items
    # and scored better than the statically configured one (which might accept too much low-density garbage
    # or get stuck evicting badly if its prediction is completely misaligned)
    # Actually, GDTE with too low theta will accept everything and rely purely on eviction.
    # The true test is that dynamic_gdte tracks the best shadow.
    assert dynamic_state.net_value >= static_state.net_value

    # Further check: at the end, the chosen theta should be the high one (30.0)
    last_chosen = dynamic_gdte.history[-1]["chosen_theta"]
    assert last_chosen == 30.0

def test_shadow_ensemble_basic():
    items = [
        Item(1, 0.5, 5.0), # rho = 10
        Item(2, 0.5, 5.0), # rho = 10
        Item(3, 0.5, 1.0)  # rho = 2
    ]
    ensemble = ShadowEnsembleGDTE(capacity=1.0, theta_candidates=[2.0, 10.0])
    state = ensemble.process_sequence(items)

    # Should accept 1 and 2, reject 3
    assert len(state.items) == 2
    assert sum(it.value for it in state.items) == 10.0
