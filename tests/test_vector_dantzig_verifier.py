"""
Unit tests for the Multi-Dimensional Dantzig Verifier.
"""

import numpy as np
import pytest
from src.vector_models import VectorItem
from src.vector_dantzig_verifier import (
    compute_1d_dantzig_bound,
    compute_multidimensional_dantzig_bound,
    verify_dantzig_bounds
)

def test_1d_dantzig_bound_basic():
    items = [
        VectorItem(0, np.array([2.0, 1.0]), 10.0), # d=0 density: 5.0
        VectorItem(1, np.array([1.0, 3.0]), 8.0),  # d=0 density: 8.0
        VectorItem(2, np.array([3.0, 2.0]), 12.0)  # d=0 density: 4.0
    ]
    # In dimension 0: item 1 (density 8), item 0 (density 5), item 2 (density 4)
    # Capacity = 2.5
    # Packed: item 1 (w=1.0, v=8.0), remaining = 1.5
    # item 0 (w=2.0, v=10.0), can pack 1.5/2.0 = 0.75 -> v = 7.5
    # Total bound = 8.0 + 7.5 = 15.5

    bound = compute_1d_dantzig_bound(items, 2.5, 0)
    assert np.isclose(bound, 15.5)

def test_multidimensional_dantzig_bound():
    items = [
        VectorItem(0, np.array([2.0, 1.0]), 10.0),
        VectorItem(1, np.array([1.0, 3.0]), 8.0),
        VectorItem(2, np.array([3.0, 2.0]), 12.0)
    ]
    capacities = np.array([2.5, 4.0])

    # Dim 0 bound = 15.5
    # Dim 1:
    # item 0: v/w = 10/1 = 10.0
    # item 2: v/w = 12/2 = 6.0
    # item 1: v/w = 8/3 = 2.66
    # Capacity = 4.0
    # item 0 (w=1.0, v=10.0), rem = 3.0
    # item 2 (w=2.0, v=12.0), rem = 1.0
    # item 1 (w=3.0, v=8.0), can pack 1.0/3.0 -> v = 2.666...
    # Total = 10.0 + 12.0 + 8.0/3 = 24.66666...

    bound0 = compute_1d_dantzig_bound(items, 2.5, 0)
    bound1 = compute_1d_dantzig_bound(items, 4.0, 1)

    assert np.isclose(bound0, 15.5)
    assert np.isclose(bound1, 24.666666666666668)

    multi_bound = compute_multidimensional_dantzig_bound(items, capacities)
    assert np.isclose(multi_bound, 15.5)

def test_verify_dantzig_bounds():
    items = [
        VectorItem(0, np.array([2.0, 1.0]), 10.0),
        VectorItem(1, np.array([1.0, 3.0]), 8.0),
        VectorItem(2, np.array([3.0, 2.0]), 12.0)
    ]
    capacities = np.array([2.5, 4.0])

    result = verify_dantzig_bounds(items, capacities)
    assert result["is_valid"] == 1.0
    assert result["dantzig_bound"] >= result["lp_opt"]

def test_zero_capacity():
    items = [VectorItem(0, np.array([1.0]), 10.0)]
    capacities = np.array([0.0])

    result = verify_dantzig_bounds(items, capacities)
    assert result["dantzig_bound"] == 0.0
    assert result["lp_opt"] == 0.0

def test_zero_weight_item():
    # Item with 0 weight in dim 0, shouldn't cause division by zero
    items = [
        VectorItem(0, np.array([0.0, 1.0]), 10.0),
        VectorItem(1, np.array([1.0, 1.0]), 5.0)
    ]
    capacities = np.array([1.0, 1.0])

    bound0 = compute_1d_dantzig_bound(items, 1.0, 0)
    # dim 0 capacity 1.0. item 0 has density inf. packs fully, rem 1.0.
    # item 1 packs fully. total = 15.0
    assert np.isclose(bound0, 15.0)

    result = verify_dantzig_bounds(items, capacities)
    assert result["is_valid"] == 1.0
