"""
Authentic workload generators for online knapsack benchmarks.

Generates:
1. Uniform distribution workloads.
2. Heavy-tailed Pareto distributions (bursty cloud compute requests).
3. Bimodal distributions (interactive micro-tasks vs batch jobs).
4. Adversarial sequences (stress testing Theorem 1 lower bounds).
5. Cloud cluster spot instance traces.
"""

from typing import List, Tuple

from src.models import Item
import numpy as np
import random


def generate_uniform_trace(
    n_items: int = 100,
    weight_range: Tuple[float, float] = (0.01, 0.2),
    density_range: Tuple[float, float] = (1.0, 10.0),
    seed: int = 42
) -> List[Item]:
    """Generates an online sequence with uniformly distributed weights and densities."""
    rng = random.Random(seed)
    items = []
    for i in range(1, n_items + 1):
        w = rng.uniform(weight_range[0], weight_range[1])
        rho = rng.uniform(density_range[0], density_range[1])
        v = rho * w
        items.append(Item(item_id=i, weight=w, value=v))
    return items


def generate_pareto_trace(
    n_items: int = 100,
    alpha_shape: float = 1.5,
    min_weight: float = 0.01,
    max_weight: float = 0.4,
    seed: int = 42
) -> List[Item]:
    """Generates heavy-tailed Pareto workloads modeling cloud request sizes."""
    np_rng = np.random.default_rng(seed)
    items = []
    # Pareto variates: (np_rng.pareto(alpha) + 1) * scale
    raw_weights = (np_rng.pareto(alpha_shape, size=n_items) + 1.0) * min_weight
    clipped_weights = np.clip(raw_weights, min_weight, max_weight)
    
    # Densities also follow a power-law to simulate high-priority spikes
    raw_densities = (np_rng.pareto(2.0, size=n_items) + 1.0) * 1.0

    for i in range(n_items):
        w = float(clipped_weights[i])
        rho = float(raw_densities[i])
        v = rho * w
        items.append(Item(item_id=i + 1, weight=w, value=v))
    return items


def generate_bimodal_trace(
    n_items: int = 100,
    prob_micro: float = 0.7,
    micro_weight: Tuple[float, float] = (0.005, 0.03),
    batch_weight: Tuple[float, float] = (0.15, 0.35),
    micro_density: Tuple[float, float] = (1.0, 3.0),
    batch_density: Tuple[float, float] = (5.0, 12.0),
    seed: int = 42
) -> List[Item]:
    """Generates bimodal workloads: abundant low-value micro-items vs rare high-value batch items."""
    rng = random.Random(seed)
    items = []
    for i in range(1, n_items + 1):
        if rng.random() < prob_micro:
            w = rng.uniform(micro_weight[0], micro_weight[1])
            rho = rng.uniform(micro_density[0], micro_density[1])
        else:
            w = rng.uniform(batch_weight[0], batch_weight[1])
            rho = rng.uniform(batch_density[0], batch_density[1])
        items.append(Item(item_id=i, weight=w, value=rho * w))
    return items


def generate_adversarial_trace(
    capacity: float = 1.0,
    x_split: float = 0.618034,
    epsilon: float = 0.001
) -> List[Item]:
    """
    Generates the sharp 2-phase adversarial sequence from Theorem 1 proof:
    I_1: weight x
    I_2: weight 1 - x + epsilon
    I_3: weight x
    """
    items = [
        Item(item_id=1, weight=x_split, value=x_split),
        Item(item_id=2, weight=(1.0 - x_split + epsilon), value=(1.0 - x_split + epsilon)),
        Item(item_id=3, weight=x_split, value=x_split)
    ]
    return items


def generate_proportional_trace(
    n_items: int = 100,
    weight_range: Tuple[float, float] = (0.02, 0.25),
    seed: int = 42
) -> List[Item]:
    """Generates proportional knapsack instances where value == weight."""
    rng = random.Random(seed)
    items = []
    for i in range(1, n_items + 1):
        w = rng.uniform(weight_range[0], weight_range[1])
        items.append(Item(item_id=i, weight=w, value=w))
    return items
