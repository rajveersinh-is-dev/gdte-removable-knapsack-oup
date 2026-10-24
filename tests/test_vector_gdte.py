"""
Tests for Vector GDTE logic.
"""

import pytest
import numpy as np
from src.vector_models import VectorItem
from src.vector_gdte import VectorGuardedDualThresholdEviction

def test_vector_gdte_basic():
    caps = np.array([1.0, 1.0])
    duals = np.array([10.0, 10.0]) # uniform cost
    gdte = VectorGuardedDualThresholdEviction(caps, duals, gamma=0.1, alpha=0.9)

    it1 = VectorItem(1, np.array([0.5, 0.5]), 20.0) # density = 20 / 10 = 2.0 (core)
    it2 = VectorItem(2, np.array([0.8, 0.2]), 5.0)  # density = 5 / 10 = 0.5 (fallback)
    it3 = VectorItem(3, np.array([0.8, 0.8]), 100.0) # density = 100 / 16 = 6.25 (core)

    st = gdte.process_sequence([it1, it2, it3])

    # it1 fits. it2 fits (0.5+0.8 = 1.3 > 1.0, so it2 is REJECTED).
    # Actually wait:
    # After it1, caps rem = [0.5, 0.5].
    # it2 weights [0.8, 0.2]. Doesn't fit immediately.
    # it2 tries to evict it1? it2 density 0.5 < it1 density 2.0. So it1 sorted after it2, but it2 is arriving.
    # it2 won't evict it1 because it2 value is 5, it1 value 20.

    # st should end up with it3 and maybe it1?
    # it3 (0.8, 0.8) needs 0.8 in both. Currently it1 takes 0.5, 0.5.
    # it3 value 100. it1 value 20. (mu+gamma)*20 approx (1.618+0.1)*20 = 34.3.
    # 100 > 34.3, so it3 evicts it1.

    assert len(st.items) == 1
    assert st.items[0].item_id == 3
    assert np.isclose(st.cumulative_penalty, 0.1 * 20.0)

def test_vector_gdte_unnecessary_eviction():
    caps = np.array([1.0, 1.0])
    duals = np.array([1.0, 1.0])
    gdte = VectorGuardedDualThresholdEviction(caps, duals, gamma=0.0, alpha=0.9)

    it1 = VectorItem(1, np.array([0.0, 1.0]), 10.0)
    it2 = VectorItem(2, np.array([1.0, 0.0]), 20.0)

    gdte.process_sequence([it1, it2])

    arriving = VectorItem(3, np.array([1.0, 0.0]), 100.0)
    st = gdte.process_sequence([arriving])

    ids = [it.item_id for it in st.items]
    assert 3 in ids
    assert 1 in ids
    assert 2 not in ids
