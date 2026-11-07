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

def test_vector_dynamic_cache_eviction():
    engine = VectorDynamicCacheEngine(max_states=2)
    duals = np.array([1.0, 1.0])

    item1 = VectorItem(1, np.array([0.5, 0.5]), 10.0)
    item2 = VectorItem(2, np.array([0.2, 0.2]), 5.0)
    item3 = VectorItem(3, np.array([0.1, 0.1]), 1.0)

    state1 = VectorKnapsackState(np.array([1.0, 1.0]), [item1])
    state2 = VectorKnapsackState(np.array([1.0, 1.0]), [item1, item2])
    state3 = VectorKnapsackState(np.array([1.0, 1.0]), [item1, item2, item3])

    # Put state 1 (count: 1)
    engine.put_state([item1], duals, state1)
    # Put state 2 (count: 2)
    engine.put_state([item1, item2], duals, state2)

    # Both should be in cache
    st, idx = engine.get_state([item1], duals)
    assert st is not None and idx == 1

    # Getting state 1 moved it to the end of LRU.
    # Current LRU order: state2 (oldest), state1 (newest).

    # Put state 3 (count: 3). Eviction should trigger!
    engine.put_state([item1, item2, item3], duals, state3)

    # state2 should be evicted. state1 and state3 should remain.
    st1, idx1 = engine.get_state([item1], duals)
    assert st1 is not None and idx1 == 1

    st3, idx3 = engine.get_state([item1, item2, item3], duals)
    assert st3 is not None and idx3 == 3

    # state 2 should be gone.
    # Note: get_state returns the longest valid prefix. For [item1, item2], the longest valid is now [item1] because state2 is gone.
    st2, idx2 = engine.get_state([item1, item2], duals)
    assert idx2 == 1 # Only item1 prefix matches!
