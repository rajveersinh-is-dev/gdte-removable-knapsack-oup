"""
Tests for VectorDynamicCacheEngine.
"""

import numpy as np
from src.vector_models import VectorItem, VectorKnapsackState
from src.vector_dynamic_caching import VectorDynamicCacheEngine, _hash_array

def test_hash_array():
    arr1 = np.array([1.2345678, 9.8765432])
    arr2 = np.array([1.234568, 9.876543]) # Should hash to same due to rounding
    assert _hash_array(arr1) == _hash_array(arr2)

def test_vector_dynamic_cache_engine():
    engine = VectorDynamicCacheEngine()

    duals = np.array([1.0, 1.0])

    item1 = VectorItem(1, np.array([0.5, 0.5]), 10.0)
    item2 = VectorItem(2, np.array([0.2, 0.2]), 5.0)

    seq = [item1, item2]

    state_to_cache = VectorKnapsackState(np.array([1.0, 1.0]), [item1])

    # Empty get
    st, idx = engine.get_state(seq, duals)
    assert st is None
    assert idx == 0

    # Put item 1
    engine.put_state([item1], duals, state_to_cache)

    # Get item 1
    st2, idx2 = engine.get_state(seq, duals)
    assert st2 is not None
    assert idx2 == 1
    assert len(st2.items) == 1
    assert st2.items[0].item_id == 1

    # Mutate retrieved state, ensure cache is unaffected
    st2.items.clear()

    st3, idx3 = engine.get_state(seq, duals)
    assert len(st3.items) == 1 # Cache not corrupted
