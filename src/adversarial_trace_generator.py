"""
Adversarial trace generators for scalar knapsack benchmarks.

Generates pathological sequences designed to trigger worst-case evictions,
capacity filling cascades, and theoretical lower bounds for online removable
knapsack algorithms.
"""

from typing import List
import numpy as np
from src.models import Item

def generate_adversarial_trace(n_items: int = 100, seed: int = 42) -> List[Item]:
    """
    Generates a pathological sequence of items to trigger eviction cascades.
    The sequence is constructed by having items of progressively larger value
    densities and sizes that iteratively force out earlier items.

    Args:
        n_items: Number of items in the sequence.
        seed: Random seed.

    Returns:
        A list of adversarial Items.
    """
    np.random.seed(seed)
    items = []

    # We want a sequence where each item is slightly more dense
    # but large enough to evict the previous ones if capacity is tight.

    current_weight = 0.05
    current_density = 1.0

    for i in range(1, n_items + 1):
        # Fluctuate the weight to avoid trivial size-based sorting while generally growing
        w = np.clip(current_weight * np.random.uniform(0.9, 1.1), 0.01, 1.0)

        # Density must strictly increase to tempt the algorithm into evicting
        rho = current_density * np.random.uniform(1.05, 1.15)

        # Calculate value
        v = rho * w

        items.append(Item(item_id=i, weight=float(w), value=float(v)))

        # Slowly grow base weight and density for the next item
        current_weight = min(0.95, current_weight * 1.05)
        current_density = rho

    # Append a final massive, high-value item that forces a complete flush
    items.append(Item(item_id=n_items + 1, weight=1.0, value=current_density * 2.0))

    return items
