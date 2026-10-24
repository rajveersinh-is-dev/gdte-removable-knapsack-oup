"""
Trace generators for multidimensional knapsack workloads.
"""

import numpy as np
from typing import List
from src.vector_models import VectorItem


def generate_vector_uniform_trace(
    n_items: int = 100,
    n_dims: int = 2,
    weight_range: tuple = (0.01, 0.2),
    density_range: tuple = (0.5, 5.0),
    seed: int = 42
) -> List[VectorItem]:
    np.random.seed(seed)
    trace = []
    for i in range(1, n_items + 1):
        weights = np.random.uniform(weight_range[0], weight_range[1], size=n_dims)
        density = np.random.uniform(density_range[0], density_range[1])
        # value = density * average weight
        value = density * np.mean(weights)
        trace.append(VectorItem(i, weights, value))
    return trace


def generate_vector_pareto_trace(
    n_items: int = 100,
    n_dims: int = 2,
    seed: int = 42
) -> List[VectorItem]:
    """Generates items with Pareto-distributed weights (cloud-like workload)."""
    np.random.seed(seed)
    trace = []
    for i in range(1, n_items + 1):
        # Pareto distribution for weights, shifted and scaled
        weights = (np.random.pareto(a=2.0, size=n_dims) + 1.0) * 0.02
        weights = np.clip(weights, 0.01, 0.5) # bound the sizes

        density = np.random.uniform(0.5, 5.0)
        value = density * np.mean(weights)
        trace.append(VectorItem(i, weights, value))
    return trace


def generate_vector_proportional_trace(
    n_items: int = 100,
    n_dims: int = 2,
    seed: int = 42
) -> List[VectorItem]:
    """Generates items where value is strictly proportional to total weight (density = 1)."""
    np.random.seed(seed)
    trace = []
    for i in range(1, n_items + 1):
        weights = np.random.uniform(0.01, 0.2, size=n_dims)
        value = float(np.sum(weights)) # Value proportional to sum of resources
        trace.append(VectorItem(i, weights, value))
    return trace


def generate_vector_bimodal_trace(
    n_items: int = 100,
    n_dims: int = 2,
    seed: int = 42
) -> List[VectorItem]:
    """Generates items that are heavy in one dimension and light in others."""
    np.random.seed(seed)
    trace = []
    for i in range(1, n_items + 1):
        weights = np.random.uniform(0.01, 0.05, size=n_dims)
        heavy_dim = np.random.randint(0, n_dims)
        weights[heavy_dim] = np.random.uniform(0.1, 0.4)

        density = np.random.uniform(0.5, 3.0)
        value = density * np.mean(weights)
        trace.append(VectorItem(i, weights, value))
    return trace
