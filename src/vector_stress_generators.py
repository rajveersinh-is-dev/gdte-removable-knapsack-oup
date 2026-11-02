"""
Boundary stress trace generators for continuous float multidimensional knapsack workloads.

Generates edge cases targeting hyperplane boundaries, epsilon overflows,
orthogonal locking, and cyclic evictions.
"""

import numpy as np
from typing import List
from src.vector_models import VectorItem


def generate_hyperplane_boundary_trace(
    n_dims: int = 2,
    capacity: float = 1.0,
    n_items: int = 50,
    seed: int = 42
) -> List[VectorItem]:
    """
    Generates a trace where subsets of items exactly sum to the multi-dimensional
    capacity hyperplanes, stress testing capacity overflow checks and bounds.
    """
    np.random.seed(seed)
    trace = []

    # We want a sequence of items such that sum of subsets exactly hits `capacity`
    # We create items that have the exact same weights across all dimensions

    weight_per_item = (capacity / 2.0) / (n_items // 2)

    for i in range(1, n_items // 2 + 1):
        weights = np.ones(n_dims) * weight_per_item
        value = np.sum(weights) * 2.0
        trace.append(VectorItem(i, weights, value))

    weight_per_item2 = (capacity / 2.0) / (n_items - n_items // 2)
    for i in range(n_items // 2 + 1, n_items + 1):
        weights = np.ones(n_dims) * weight_per_item2
        value = np.sum(weights) * 2.0
        trace.append(VectorItem(i, weights, value))

    # Add one tiny item to push exactly over the edge
    tiny_weights = np.ones(n_dims) * 1e-15
    trace.append(VectorItem(n_items + 1, tiny_weights, 100.0)) # high value to force eviction

    return trace


def generate_epsilon_overflow_trace(
    n_dims: int = 2,
    capacity: float = 1.0,
    seed: int = 42
) -> List[VectorItem]:
    """
    Generates a sequence testing float accumulation error handling.
    The sum of items mathematically equals capacity + 1e-16,
    which may fit or be rejected depending on rounding.
    """
    np.random.seed(seed)
    trace = []

    # Large item
    w1 = np.ones(n_dims) * (capacity - 1e-5)
    trace.append(VectorItem(1, w1, 10.0))

    # Small item exactly filling the rest
    w2 = np.ones(n_dims) * 1e-5
    trace.append(VectorItem(2, w2, 5.0))

    # Micro item testing epsilon boundary
    w3 = np.ones(n_dims) * 1e-15
    trace.append(VectorItem(3, w3, 20.0))

    return trace


def generate_orthogonal_locking_trace(
    n_dims: int = 3,
    capacity: float = 1.0,
    seed: int = 42
) -> List[VectorItem]:
    """
    Generates a trace where items are mutually exclusive along orthogonal
    resource dimensions. (e.g., Heavy in CPU, heavy in Memory, heavy in Network).
    """
    np.random.seed(seed)
    trace = []

    for i in range(1, n_dims + 1):
        weights = np.ones(n_dims) * 0.01
        weights[i - 1] = capacity - 0.05  # Heavy in one dimension
        trace.append(VectorItem(i, weights, 10.0 * i))

    # Arriving item that is moderately heavy in all dimensions,
    # requiring eviction of multiple or all orthogonal items
    weights_all = np.ones(n_dims) * (capacity / n_dims + 0.1)
    trace.append(VectorItem(n_dims + 1, weights_all, 100.0))

    return trace


def generate_cyclic_eviction_trace(
    n_dims: int = 2,
    capacity: float = 1.0,
    n_cycles: int = 5,
    seed: int = 42
) -> List[VectorItem]:
    """
    Generates a trace forcing repeated upgrade/eviction cycles to stress
    the fallback vs core tier protection mechanisms.
    """
    np.random.seed(seed)
    trace = []
    item_id = 1

    current_value = 10.0
    for cycle in range(n_cycles):
        # Item that fills the knapsack
        weights = np.ones(n_dims) * (capacity - 0.1)
        trace.append(VectorItem(item_id, weights, current_value))
        item_id += 1

        # New item with slightly more value (to force upgrade)
        current_value *= 1.5 # 1.5x value to surpass gamma threshold
        weights2 = np.ones(n_dims) * (capacity - 0.1)
        trace.append(VectorItem(item_id, weights2, current_value))
        item_id += 1

    return trace
