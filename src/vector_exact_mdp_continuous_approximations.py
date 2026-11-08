"""
Exact Continuous Probability Approximations for Vector MDP Subsystem.

Provides strict rational fraction discretization mappings for multi-dimensional continuous distribution models
(Uniform, Bimodal, Pareto) to support exact rigorous generation over dimensional boundaries.
"""

from fractions import Fraction
from typing import List, Dict, Any, Callable

def discretize_vector_continuous_uniform(items: List[Any]) -> Dict[Any, Fraction]:
    """
    Uniform distribution approximation mapped exactly over fractional buckets.
    Given `items`, assign probabilities uniformly. Since continuous uniform over identical samples
    yields identical probabilities per sample in discrete space, this maps to equal fractions.
    """
    n = len(items)
    if n == 0:
        return {}
    prob = Fraction(1, n)
    return {item: prob for item in items}


def discretize_vector_continuous_bimodal(
    items: List[Any],
    small_threshold_func: Callable,
    prob_small: Fraction = Fraction(1, 2)
) -> Dict[Any, Fraction]:
    """
    Discretizes a bimodal distribution across items.
    `small_threshold_func` takes an item and returns True if it's considered 'small'.
    """
    if not items:
        return {}

    small_items = [it for it in items if small_threshold_func(it)]
    large_items = [it for it in items if not small_threshold_func(it)]

    dist = {}

    n_small = len(small_items)
    if n_small > 0:
        p_s = prob_small / Fraction(n_small)
        for it in small_items:
            dist[it] = p_s

    n_large = len(large_items)
    if n_large > 0:
        prob_large = Fraction(1) - prob_small
        p_l = prob_large / Fraction(n_large)
        for it in large_items:
            dist[it] = p_l

    return dist


def discretize_vector_continuous_pareto(items: List[Any], sort_key_func: Callable, alpha: float = 1.16) -> Dict[Any, Fraction]:
    """
    Maps a continuous Pareto distribution (heavy-tailed) exactly.
    Sorts items by `sort_key_func` (typically some norm of the weights or scalarized density)
    and applies Pareto PDF shape which is then strictly normalized to fractional probabilities
    summing exactly to 1.
    """
    n = len(items)
    if n == 0:
        return {}

    sorted_items = sorted(items, key=sort_key_func)

    probs_float = [1.0 / ((i + 1) ** (alpha + 1)) for i in range(n)]
    sum_probs = sum(probs_float)
    probs_float = [p / sum_probs for p in probs_float]

    dist = {}
    remaining_prob = Fraction(1)

    # We round strictly to ensure bounded denominator to avoid arbitrary precision explosions
    for i in range(n - 1):
        f = Fraction(probs_float[i]).limit_denominator(1000000)
        if f > remaining_prob:
            f = remaining_prob
        dist[sorted_items[i]] = f
        remaining_prob -= f

    dist[sorted_items[-1]] = remaining_prob

    return dist
