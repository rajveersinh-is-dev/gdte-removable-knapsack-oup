"""
Exact arithmetic boundary stress generators using fractions.Fraction.

Provides exact rational counterparts to the continuous float stress generators
to evaluate strict numerical boundaries without floating-point drift.
"""

from fractions import Fraction
from typing import List
from src.exact_models import ExactItem
from src.vector_exact_models import ExactVectorItem


def generate_exact_hyperplane_boundary_trace(
    n_dims: int = 2,
    capacity: Fraction = Fraction(1),
    n_items: int = 10
) -> List[ExactVectorItem]:
    """
    Generates an exact rational trace where subsets of items sum perfectly
    to the capacity hyperplanes.
    """
    trace = []

    # We will split capacity among n_items evenly
    weight_per_item = capacity / Fraction(n_items)

    for i in range(1, n_items + 1):
        weights = [weight_per_item for _ in range(n_dims)]
        value = Fraction(2) * sum(weights)
        trace.append(ExactVectorItem(i, weights, value))

    # Add a tiny epsilon item that should mathematically NOT fit
    tiny_weight = [Fraction(1, 10**10) for _ in range(n_dims)]
    trace.append(ExactVectorItem(n_items + 1, tiny_weight, Fraction(100)))

    return trace


def generate_exact_epsilon_overflow_trace(
    n_dims: int = 2,
    capacity: Fraction = Fraction(1)
) -> List[ExactVectorItem]:
    """
    Generates a sequence testing exact mathematical boundary vs float precision limit.
    """
    trace = []

    # Large item
    w1 = [capacity - Fraction(1, 1000) for _ in range(n_dims)]
    trace.append(ExactVectorItem(1, w1, Fraction(10)))

    # Small item exactly filling the rest
    w2 = [Fraction(1, 1000) for _ in range(n_dims)]
    trace.append(ExactVectorItem(2, w2, Fraction(5)))

    # Micro item testing boundary
    w3 = [Fraction(1, 10**16) for _ in range(n_dims)]
    trace.append(ExactVectorItem(3, w3, Fraction(20)))

    return trace


def generate_exact_orthogonal_locking_trace(
    n_dims: int = 3,
    capacity: Fraction = Fraction(1)
) -> List[ExactVectorItem]:
    """
    Exact rational orthogonal locking trace.
    """
    trace = []

    for i in range(1, n_dims + 1):
        weights = [Fraction(1, 100) for _ in range(n_dims)]
        weights[i - 1] = capacity - Fraction(5, 100)
        trace.append(ExactVectorItem(i, weights, Fraction(10 * i)))

    # Arriving item that is moderately heavy in all dimensions
    weights_all = [capacity / Fraction(n_dims) + Fraction(1, 10) for _ in range(n_dims)]
    trace.append(ExactVectorItem(n_dims + 1, weights_all, Fraction(100)))

    return trace
