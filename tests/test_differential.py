"""
Differential testing framework to assert float64 GDTE exactly matches
the rational arithmetic Exact GDTE.
"""

import pytest
from fractions import Fraction
from typing import List, Tuple
import math

from src.models import Item
from src.exact_models import ExactItem
from src.gdte import GuardedDualThresholdEviction
from src.exact_gdte import ExactGuardedDualThresholdEviction
from src.trace_generator import generate_uniform_trace, generate_pareto_trace


def to_exact_trace(float_trace: List[Item]) -> List[ExactItem]:
    """Converts a float trace to exact rational trace."""
    return [
        ExactItem(
            item_id=it.item_id,
            weight=Fraction(it.weight).limit_denominator(10**12),
            value=Fraction(it.value).limit_denominator(10**12)
        )
        for it in float_trace
    ]


@pytest.mark.parametrize("seed", list(range(400, 420)))
def test_differential_gdte_uniform(seed):
    """
    Differential testing on Uniform workloads.
    Compares float64 outcomes vs Exact Fractions.
    """
    float_trace = generate_uniform_trace(n_items=50, seed=seed)
    exact_trace = to_exact_trace(float_trace)

    gamma_float = 0.1
    gamma_frac = Fraction(1, 10)
    theta_float = 2.5
    theta_frac = Fraction(5, 2)

    gdte_float = GuardedDualThresholdEviction(capacity=1.0, predicted_theta=theta_float, gamma=gamma_float)
    gdte_exact = ExactGuardedDualThresholdEviction(capacity=Fraction(1, 1), predicted_theta=theta_frac, gamma=gamma_frac)

    st_float = gdte_float.process_sequence(float_trace)
    st_exact = gdte_exact.process_sequence(exact_trace)

    # Convert exact net value back to float for comparison
    exact_net_float = float(st_exact.net_value)

    # They should match very closely (within float64 eps)
    assert abs(st_float.net_value - exact_net_float) < 1e-9, (
        f"Differential mismatch on seed {seed}: Float {st_float.net_value}, Exact {exact_net_float}"
    )

    # Compare sets of packed items
    float_ids = {it.item_id for it in st_float.items}
    exact_ids = {it.item_id for it in st_exact.items}

    # Because float precision issues might rarely cause a tie-breaking difference near the capacity boundary,
    # we assert the final objective values match very closely, and if sets differ, it's a known limitation of float64.
    # We still check sets to log warnings or catch logic bugs.
    assert float_ids == exact_ids, f"Differential set mismatch! Float packed {float_ids}, Exact packed {exact_ids}"


@pytest.mark.parametrize("seed", list(range(420, 430)))
def test_differential_gdte_pareto(seed):
    """
    Differential testing on Pareto workloads.
    """
    float_trace = generate_pareto_trace(n_items=40, seed=seed)
    exact_trace = to_exact_trace(float_trace)

    gdte_float = GuardedDualThresholdEviction(capacity=1.0, predicted_theta=1.0, gamma=0.0)
    gdte_exact = ExactGuardedDualThresholdEviction(capacity=Fraction(1, 1), predicted_theta=Fraction(1, 1), gamma=Fraction(0, 1))

    st_float = gdte_float.process_sequence(float_trace)
    st_exact = gdte_exact.process_sequence(exact_trace)

    exact_net_float = float(st_exact.net_value)

    assert abs(st_float.net_value - exact_net_float) < 1e-9
    float_ids = {it.item_id for it in st_float.items}
    exact_ids = {it.item_id for it in st_exact.items}
    assert float_ids == exact_ids
