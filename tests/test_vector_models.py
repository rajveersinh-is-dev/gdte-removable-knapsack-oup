"""
Unit tests for vector models.
"""

import pytest
import numpy as np
from src.vector_models import VectorItem, VectorKnapsackState, solve_fractional_vector_knapsack_opt

def test_vector_item():
    it = VectorItem(1, np.array([0.1, 0.2]), 1.0)
    duals = np.array([2.0, 3.0])
    # cost = 0.1*2 + 0.2*3 = 0.2 + 0.6 = 0.8
    # density = 1.0 / 0.8 = 1.25
    assert np.isclose(it.scalarized_density(duals), 1.25)

def test_vector_knapsack_state():
    state = VectorKnapsackState(capacities=np.array([1.0, 1.0]), items=[])
    it1 = VectorItem(1, np.array([0.5, 0.2]), 1.0)
    it2 = VectorItem(2, np.array([0.1, 0.7]), 2.0)
    state.items.extend([it1, it2])

    assert np.allclose(state.current_weights, np.array([0.6, 0.9]))
    assert np.allclose(state.remaining_capacities, np.array([0.4, 0.1]))
    assert np.isclose(state.net_value, 3.0)

def test_fractional_vector_solver():
    items = [
        VectorItem(1, np.array([0.5, 0.1]), 10.0),
        VectorItem(2, np.array([0.1, 0.5]), 10.0),
        VectorItem(3, np.array([1.0, 1.0]), 5.0)
    ]
    capacities = np.array([1.0, 1.0])
    val, duals, packed = solve_fractional_vector_knapsack_opt(items, capacities)
    # The optimal is to take item 1 and item 2 fully.
    # Total weight = [0.6, 0.6]
    # We still have [0.4, 0.4] remaining.
    # We can fractionally take 0.4 of item 3.
    # Total val = 10 + 10 + 0.4*5 = 22.0
    assert np.isclose(val, 22.0)
    assert len(packed) == 3
