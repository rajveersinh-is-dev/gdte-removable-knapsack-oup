"""
Adversarial trace generators for vector knapsack benchmarks.

Generates pathological sequences designed to trigger worst-case evictions,
shifting bottlenecks, and multi-dimensional capacity fragmentation for
online removable vector knapsack algorithms.
"""

from typing import List
import numpy as np
from src.vector_models import VectorItem

def generate_vector_adversarial_trace(n_items: int = 100, n_dims: int = 2, seed: int = 42) -> List[VectorItem]:
    """
    Generates a sequence of vector items with orthogonal resource bottlenecks.
    The sequence is designed to pack one dimension tightly, then introduce
    highly valuable items that are heavy in the other dimensions, forcing
    complex multi-dimensional eviction decisions.

    Args:
        n_items: Number of items in the sequence.
        n_dims: Number of resource dimensions.
        seed: Random seed.

    Returns:
        A list of adversarial VectorItems.
    """
    np.random.seed(seed)
    items = []

    current_density = 1.0

    for i in range(1, n_items + 1):
        # Alternate heavy dimensions to force shifting bottlenecks
        heavy_dim = i % n_dims

        weights = np.random.uniform(0.01, 0.05, size=n_dims)
        weights[heavy_dim] = np.random.uniform(0.5, 0.9)  # Very heavy in one dim

        # Slowly increase density to incentivize evicting older items
        current_density *= np.random.uniform(1.02, 1.1)

        # Value is density * average weight
        v = current_density * np.mean(weights)

        items.append(VectorItem(item_id=i, weights=weights, value=float(v)))

    # Append a final massive item that is heavy across all dimensions
    final_weights = np.array([0.9] * n_dims)
    final_value = current_density * 2.0 * np.mean(final_weights)
    items.append(VectorItem(item_id=n_items + 1, weights=final_weights, value=float(final_value)))

    return items
