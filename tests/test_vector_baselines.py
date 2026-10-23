"""
Tests for vector baselines.
"""

import pytest
import numpy as np
from src.vector_models import VectorItem
from src.vector_baselines import VectorGreedyNoEviction, VectorStaticThreshold

def test_greedy_no_evict():
    caps = np.array([1.0, 1.0])
    greedy = VectorGreedyNoEviction(caps)
    it1 = VectorItem(1, np.array([0.6, 0.6]), 10.0)
    it2 = VectorItem(2, np.array([0.5, 0.5]), 100.0)
    st = greedy.process_sequence([it1, it2])
    assert len(st.items) == 1
    assert st.items[0].item_id == 1

def test_static_threshold():
    caps = np.array([1.0, 1.0])
    duals = np.array([1.0, 1.0])
    st_algo = VectorStaticThreshold(caps, duals, threshold=2.0)

    it1 = VectorItem(1, np.array([0.5, 0.5]), 0.5) # rho = 0.5 / 1.0 = 0.5 (rejected)
    it2 = VectorItem(2, np.array([0.2, 0.2]), 10.0) # rho = 10 / 0.4 = 25 (accepted)
    st = st_algo.process_sequence([it1, it2])

    assert len(st.items) == 1
    assert st.items[0].item_id == 2
