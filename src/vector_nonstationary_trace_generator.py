"""
Non-stationary workload generators for multi-dimensional vector knapsack benchmarks.

Generates multi-dimensional sequences with distribution shifts (concept drift) in
resource requirements and values, useful for evaluating adaptive vector algorithms
like Vector Shadow Ensemble GDTE.
"""

from typing import List, Tuple
import random
import numpy as np
from src.vector_models import VectorItem

def generate_vector_phased_trace(
    n_items_per_phase: List[int],
    density_ranges_per_phase: List[Tuple[float, float]],
    n_dims: int = 2,
    weight_range: Tuple[float, float] = (0.01, 0.2),
    seed: int = 42
) -> List[VectorItem]:
    """
    Generates a sequence of vector items undergoing abrupt distribution shifts.

    Args:
        n_items_per_phase: List specifying the number of items in each phase.
        density_ranges_per_phase: List of (min_density, max_density) tuples for each phase.
        n_dims: Number of resource dimensions.
        weight_range: (min_weight, max_weight) uniformly drawn for each dimension.
        seed: Random seed for reproducibility.

    Returns:
        List of VectorItem representing the non-stationary trace.
    """
    if len(n_items_per_phase) != len(density_ranges_per_phase):
        raise ValueError("Length of n_items_per_phase must match density_ranges_per_phase.")

    rng = np.random.default_rng(seed)
    items = []
    item_id_counter = 1

    for phase_idx, (n_items, density_range) in enumerate(zip(n_items_per_phase, density_ranges_per_phase)):
        for _ in range(n_items):
            weights = rng.uniform(weight_range[0], weight_range[1], size=n_dims)
            density = rng.uniform(density_range[0], density_range[1])

            # Value is density times the mean of weights (similar to uniform trace)
            value = density * np.mean(weights)
            items.append(VectorItem(item_id=item_id_counter, weights=weights, value=value))
            item_id_counter += 1

    return items

def generate_vector_periodic_drift_trace(
    n_items: int = 300,
    base_density: float = 5.0,
    drift_amplitude: float = 4.0,
    period: int = 100,
    drift_type: str = "sinusoidal",
    n_dims: int = 2,
    weight_range: Tuple[float, float] = (0.01, 0.2),
    seed: int = 42
) -> List[VectorItem]:
    """
    Generates a sequence of vector items where density follows a periodic pattern,
    such as sinusoidal or saw-tooth.
    """
    rng = np.random.default_rng(seed)
    items = []

    for i in range(1, n_items + 1):
        weights = rng.uniform(weight_range[0], weight_range[1], size=n_dims)

        if drift_type == "sinusoidal":
            phase = 2.0 * np.pi * i / period
            mean_rho = base_density + drift_amplitude * np.sin(phase)
        elif drift_type == "saw-tooth":
            phase = (i % period) / period
            mean_rho = base_density - drift_amplitude + 2.0 * drift_amplitude * phase
        else:
            raise ValueError(f"Unknown drift_type: {drift_type}")

        mean_rho = max(0.1, mean_rho) # Ensure strictly positive

        density = rng.uniform(max(0.1, mean_rho - 1.0), mean_rho + 1.0)
        value = density * float(np.mean(weights))
        items.append(VectorItem(item_id=i, weights=weights, value=value))

    return items
