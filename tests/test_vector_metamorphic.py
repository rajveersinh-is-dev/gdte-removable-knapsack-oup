"""
Metamorphic testing for Exact Vector GDTE to ensure properties hold mathematically.
"""

import pytest
from fractions import Fraction
from src.vector_exact_models import ExactVectorItem
from src.vector_exact_gdte import ExactVectorGuardedDualThresholdEviction

def test_vector_metamorphic_scaling():
    trace_base = [
        ExactVectorItem(1, [Fraction(1, 2), Fraction(1, 4)], Fraction(2)),
        ExactVectorItem(2, [Fraction(1, 4), Fraction(1, 2)], Fraction(5))
    ]

    k = Fraction(7, 3)

    trace_scaled = [
        ExactVectorItem(it.item_id, [w * k for w in it.weights], it.value * k)
        for it in trace_base
    ]

    caps_base = [Fraction(1), Fraction(1)]
    caps_scaled = [Fraction(1) * k, Fraction(1) * k]
    duals = [Fraction(1), Fraction(2)]

    gdte_base = ExactVectorGuardedDualThresholdEviction(capacities=caps_base, predicted_dual_prices=duals, gamma=Fraction(1, 10))
    gdte_scaled = ExactVectorGuardedDualThresholdEviction(capacities=caps_scaled, predicted_dual_prices=duals, gamma=Fraction(1, 10))

    st_base = gdte_base.process_sequence(trace_base)
    st_scaled = gdte_scaled.process_sequence(trace_scaled)

    ids_base = {it.item_id for it in st_base.items}
    ids_scaled = {it.item_id for it in st_scaled.items}

    assert ids_base == ids_scaled
    assert st_scaled.net_value == st_base.net_value * k

def test_vector_metamorphic_fragmentation():
    item = ExactVectorItem(1, [Fraction(1, 2), Fraction(1, 3)], Fraction(2))

    fragments = [
        ExactVectorItem(10 + i, [w / Fraction(5) for w in item.weights], item.value / Fraction(5))
        for i in range(5)
    ]

    caps = [Fraction(1), Fraction(1)]
    duals = [Fraction(1), Fraction(1)]

    gdte_base = ExactVectorGuardedDualThresholdEviction(caps, duals)
    gdte_frag = ExactVectorGuardedDualThresholdEviction(caps, duals)

    st_base = gdte_base.process_sequence([item])
    st_frag = gdte_frag.process_sequence(fragments)

    assert st_base.net_value == st_frag.net_value
    assert st_base.current_weights == st_frag.current_weights
