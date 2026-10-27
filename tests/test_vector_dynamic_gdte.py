import pytest
import numpy as np
from src.vector_models import VectorItem
from src.vector_gdte import VectorGuardedDualThresholdEviction
from src.vector_dynamic_gdte import VectorShadowEnsembleGDTE
from src.vector_nonstationary_trace_generator import generate_vector_phased_trace

def test_vector_shadow_ensemble_adaptation():
    # We create a sequence of items where early items have low value,
    # and later items have higher value.
    # The key to testing this is finding a situation where one set of dual prices
    # allows the upgrade (fallback evicting core) while another set of dual prices
    # blocks it because both are core or both are fallback.

    n_dims = 2
    trace = []
    # Phase 1: low value
    for i in range(50):
        trace.append(VectorItem(i+1, np.array([0.5, 0.5]), 1.0)) # value=1, density=1

    # Phase 2: high value
    for i in range(50):
        trace.append(VectorItem(i+51, np.array([0.5, 0.5]), 1.4)) # value=1.4, density=1.4

    capacities = np.array([1.0, 1.0])

    # Run Static Vector GDTE with a bad prediction (stuck on Phase 1 density)
    # With cand=[2.0, 2.0], both items are fallback (density < 0.9 * 2.0).
    # Since both are fallback, eviction requires the mu+gamma barrier (1.54).
    # Since 1.4 < 1.54, eviction is blocked.
    static_gdte = VectorGuardedDualThresholdEviction(
        capacities=capacities,
        predicted_dual_prices=np.array([2.0, 2.0]),
        gamma=0.2
    )
    static_state = static_gdte.process_sequence(trace)
    assert static_state.net_value == 2.0

    # Run Adaptive Vector GDTE
    # The [1.4, 1.4] candidate will see Phase 1 items as fallback and Phase 2 items as core.
    # A core item evicting a fallback item only requires the (1+gamma) barrier (1.2).
    # Since 1.4 >= 1.2, eviction is allowed, and net_value will be 2 * 1.4 - 2 * 0.2 = 2.4.
    dynamic_gdte = VectorShadowEnsembleGDTE(
        capacities=capacities,
        dual_price_candidates=[
            np.array([2.0, 2.0]),
            np.array([1.4, 1.4])
        ],
        gamma=0.2
    )
    dynamic_state = dynamic_gdte.process_sequence(trace)

    # Check that Adaptive Vector GDTE successfully adapted to the high-density items
    assert dynamic_state.net_value >= static_state.net_value
    assert dynamic_state.net_value == 2.4

    # Further check: at the end, the chosen dual prices should be the optimal one ([1.4, 1.4])
    last_chosen = dynamic_gdte.history[-1]["chosen_dual_prices"]
    np.testing.assert_allclose(last_chosen, np.array([1.4, 1.4]))

def test_vector_shadow_ensemble_basic():
    capacities = np.array([1.0, 1.0])
    items = [
        # high value, fits
        VectorItem(1, np.array([0.5, 0.5]), 5.0), # density approx 10
        VectorItem(2, np.array([0.5, 0.5]), 5.0), # density approx 10
        # low value, doesn't fit without eviction (but we want it rejected)
        VectorItem(3, np.array([0.5, 0.5]), 1.0)  # density approx 2
    ]
    ensemble = VectorShadowEnsembleGDTE(
        capacities=capacities,
        dual_price_candidates=[
            np.array([2.0, 2.0]),
            np.array([10.0, 10.0])
        ]
    )
    state = ensemble.process_sequence(items)

    # Should accept 1 and 2, reject 3
    assert len(state.items) == 2
    assert sum(it.value for it in state.items) == 10.0