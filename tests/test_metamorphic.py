"""
Metamorphic testing to ensure mathematical properties (scaling, fragmentation)
hold across exact arithmetic solver.
"""

import pytest
from fractions import Fraction
from src.exact_models import ExactItem
from src.exact_gdte import ExactGuardedDualThresholdEviction


def test_metamorphic_scaling():
    """
    If capacity, weights, and values are scaled by a constant k,
    the resulting packing decisions must be identical, and final net value
    must be exactly k times the original net value.
    """
    trace_base = [
        ExactItem(1, Fraction(1, 2), Fraction(2, 1)),
        ExactItem(2, Fraction(3, 4), Fraction(5, 1)),
        ExactItem(3, Fraction(1, 4), Fraction(1, 1))
    ]

    k = Fraction(7, 3)

    trace_scaled = [
        ExactItem(it.item_id, it.weight * k, it.value * k)
        for it in trace_base
    ]

    gdte_base = ExactGuardedDualThresholdEviction(capacity=Fraction(1, 1), gamma=Fraction(1, 10))
    gdte_scaled = ExactGuardedDualThresholdEviction(capacity=Fraction(1, 1) * k, gamma=Fraction(1, 10))

    st_base = gdte_base.process_sequence(trace_base)
    st_scaled = gdte_scaled.process_sequence(trace_scaled)

    # Decisions must match
    ids_base = {it.item_id for it in st_base.items}
    ids_scaled = {it.item_id for it in st_scaled.items}

    assert ids_base == ids_scaled

    # Value must scale exactly
    assert st_scaled.net_value == st_base.net_value * k


def test_metamorphic_fragmentation():
    """
    If an item is split into smaller identical-density fragments,
    and they arrive consecutively, the result should closely approximate
    (or exactly match) the unfragmented item.
    """
    item = ExactItem(1, Fraction(1, 2), Fraction(2, 1))

    # Fragment it into 5 parts
    fragments = [
        ExactItem(10 + i, item.weight / Fraction(5, 1), item.value / Fraction(5, 1))
        for i in range(5)
    ]

    gdte_base = ExactGuardedDualThresholdEviction(capacity=Fraction(1, 1))
    gdte_frag = ExactGuardedDualThresholdEviction(capacity=Fraction(1, 1))

    st_base = gdte_base.process_sequence([item])
    st_frag = gdte_frag.process_sequence(fragments)

    assert st_base.net_value == st_frag.net_value
    assert st_base.current_weight == st_frag.current_weight
