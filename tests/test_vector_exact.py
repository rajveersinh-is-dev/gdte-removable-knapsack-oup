"""
Differential testing between float64 Vector GDTE and Exact Vector GDTE.
"""

import pytest
import numpy as np
from fractions import Fraction
from src.vector_models import VectorItem
from src.vector_gdte import VectorGuardedDualThresholdEviction
from src.vector_exact_models import ExactVectorItem
from src.vector_exact_gdte import ExactVectorGuardedDualThresholdEviction
from src.vector_trace_generator import generate_vector_uniform_trace

from src.vector_models import solve_fractional_vector_knapsack_opt
from src.vector_exact_models import solve_exact_fractional_vector_knapsack_opt

@pytest.mark.parametrize("seed", list(range(300, 310)))
def test_vector_differential_exact(seed):
    trace = generate_vector_uniform_trace(n_items=20, n_dims=2, seed=seed)
    caps = np.array([1.0, 1.0])
    gamma = 0.05

    # Use real optimal duals
    _, duals, _ = solve_fractional_vector_knapsack_opt(trace, caps)

    # 1. Run float64
    gdte = VectorGuardedDualThresholdEviction(caps, duals, gamma=gamma)
    st = gdte.process_sequence(trace)
    float_ids = set(it.item_id for it in st.items)
    float_net = st.net_value

    # 2. Run Exact
    exact_trace = []
    for it in trace:
        exact_trace.append(ExactVectorItem(
            it.item_id,
            [Fraction(it.weights[0]).limit_denominator(10**6), Fraction(it.weights[1]).limit_denominator(10**6)],
            Fraction(it.value).limit_denominator(10**6)
        ))
    exact_caps = [Fraction(1), Fraction(1)]

    # 2.5 Exact fractional knapsack solver to get exact duals
    exact_trace = []
    for it in trace:
        exact_trace.append(ExactVectorItem(
            it.item_id,
            [Fraction(it.weights[0]).limit_denominator(10**6), Fraction(it.weights[1]).limit_denominator(10**6)],
            Fraction(it.value).limit_denominator(10**6)
        ))

    _, exact_duals, _ = solve_exact_fractional_vector_knapsack_opt(exact_trace, exact_caps)

    exact_gamma = Fraction(5, 100)

    exact_gdte = ExactVectorGuardedDualThresholdEviction(exact_caps, exact_duals, exact_gamma)
    exact_st = exact_gdte.process_sequence(exact_trace)
    exact_ids = set(it.item_id for it in exact_st.items)

    # 3. Compare
    assert float_ids == exact_ids, f"Mismatch in packed sets: float {float_ids} vs exact {exact_ids}"
    assert np.isclose(float_net, float(exact_st.net_value), atol=1e-5)

def test_exact_vector_gdte_unnecessary_eviction():
    caps = [Fraction(1), Fraction(1)]
    duals = [Fraction(1), Fraction(1)]
    gdte = ExactVectorGuardedDualThresholdEviction(caps, duals, gamma=Fraction(0), alpha=Fraction(9, 10))

    it1 = ExactVectorItem(1, [Fraction(0), Fraction(1)], Fraction(10))
    it2 = ExactVectorItem(2, [Fraction(1), Fraction(0)], Fraction(20))

    gdte.process_sequence([it1, it2])

    arriving = ExactVectorItem(3, [Fraction(1), Fraction(0)], Fraction(100))
    st = gdte.process_sequence([arriving])

    ids = [it.item_id for it in st.items]
    assert 3 in ids
    assert 1 in ids
    assert 2 not in ids
