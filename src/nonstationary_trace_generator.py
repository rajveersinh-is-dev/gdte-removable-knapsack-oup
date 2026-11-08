"""
Non-stationary workload generators for online knapsack benchmarks.

Generates sequences with distribution shifts (concept drift) in clearing density.
Useful for evaluating adaptive algorithms like Shadow Ensemble GDTE.
"""

from typing import List, Tuple
import random
import numpy as np
from src.models import Item

def generate_phased_trace(
    n_items_per_phase: List[int],
    density_ranges_per_phase: List[Tuple[float, float]],
    weight_range: Tuple[float, float] = (0.01, 0.2),
    seed: int = 42
) -> List[Item]:
    """
    Generates a sequence of items undergoing abrupt distribution shifts.

    Args:
        n_items_per_phase: List specifying the number of items in each phase.
        density_ranges_per_phase: List of (min_rho, max_rho) tuples for each phase.
        weight_range: (min_weight, max_weight) uniformly drawn for all items.
        seed: Random seed for reproducibility.

    Returns:
        List of Items representing the non-stationary trace.
    """
    if len(n_items_per_phase) != len(density_ranges_per_phase):
        raise ValueError("Length of n_items_per_phase must match density_ranges_per_phase.")

    rng = random.Random(seed)
    items = []
    item_id_counter = 1

    for phase_idx, (n_items, density_range) in enumerate(zip(n_items_per_phase, density_ranges_per_phase)):
        for _ in range(n_items):
            w = rng.uniform(weight_range[0], weight_range[1])
            rho = rng.uniform(density_range[0], density_range[1])
            v = rho * w
            items.append(Item(item_id=item_id_counter, weight=w, value=v))
            item_id_counter += 1

    return items

def generate_periodic_drift_trace(
    n_items: int = 300,
    base_density: float = 5.0,
    drift_amplitude: float = 4.0,
    period: int = 100,
    drift_type: str = "sinusoidal",
    weight_range: Tuple[float, float] = (0.01, 0.2),
    seed: int = 42
) -> List[Item]:
    """
    Generates a sequence of items where density follows a periodic pattern,
    such as sinusoidal or saw-tooth.
    """
    rng = random.Random(seed)
    items = []

    for i in range(1, n_items + 1):
        w = rng.uniform(weight_range[0], weight_range[1])

        if drift_type == "sinusoidal":
            phase = 2.0 * np.pi * i / period
            mean_rho = base_density + drift_amplitude * np.sin(phase)
        elif drift_type == "saw-tooth":
            phase = (i % period) / period
            mean_rho = base_density - drift_amplitude + 2.0 * drift_amplitude * phase
        else:
            raise ValueError(f"Unknown drift_type: {drift_type}")

        mean_rho = max(0.1, mean_rho) # Ensure strictly positive

        rho = rng.uniform(max(0.1, mean_rho - 1.0), mean_rho + 1.0)
        v = rho * w
        items.append(Item(item_id=i, weight=w, value=v))

    return items

def generate_smooth_drifting_trace(
    n_items: int = 200,
    base_density_mean: float = 5.0,
    density_drift_amplitude: float = 4.0,
    drift_period: int = 100,
    weight_range: Tuple[float, float] = (0.01, 0.2),
    seed: int = 42
) -> List[Item]:
    """
    Generates a sequence where the expected density drifts smoothly (e.g. sinusoidally).
    """
    rng = random.Random(seed)
    items = []

    for i in range(1, n_items + 1):
        w = rng.uniform(weight_range[0], weight_range[1])

        # Sinusoidal drift in mean density
        mean_rho = base_density_mean + density_drift_amplitude * np.sin(2.0 * np.pi * i / drift_period)
        mean_rho = max(0.1, mean_rho) # ensure strictly positive

        # Add local uniform noise around the drifting mean
        rho = rng.uniform(max(0.1, mean_rho - 1.0), mean_rho + 1.0)
        v = rho * w
        items.append(Item(item_id=i, weight=w, value=v))

    return items
