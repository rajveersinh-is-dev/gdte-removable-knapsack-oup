"""
Exact discrete probability distributions for MDP environments.

Provides helpers to construct uniform, pareto, and bimodal distributions
over discrete item sets using exact fractions.
"""

from fractions import Fraction
from typing import List, Dict, Any
import random

def generate_exact_uniform_distribution(items: List[Any]) -> Dict[Any, Fraction]:
    """Generates a uniform probability distribution over a finite set of items."""
    n = len(items)
    prob = Fraction(1, n)
    return {item: prob for item in items}

def generate_exact_bimodal_distribution(
    small_items: List[Any],
    large_items: List[Any],
    prob_small: Fraction = Fraction(1, 2)
) -> Dict[Any, Fraction]:
    """
    Generates a bimodal distribution with given exact probability for the small group
    and (1 - prob_small) for the large group. Items within each group are uniformly distributed.
    """
    dist = {}

    prob_large = Fraction(1) - prob_small

    n_small = len(small_items)
    if n_small > 0:
        p_s = prob_small / Fraction(n_small)
        for item in small_items:
            dist[item] = dist.get(item, Fraction(0)) + p_s

    n_large = len(large_items)
    if n_large > 0:
        p_l = prob_large / Fraction(n_large)
        for item in large_items:
            dist[item] = dist.get(item, Fraction(0)) + p_l

    return dist

def generate_exact_pareto_distribution(
    items: List[Any],
    shape_parameter_approx: float = 1.16
) -> Dict[Any, Fraction]:
    """
    Generates a Pareto-like distribution over a sorted list of items.
    The items should be sorted such that items[0] is the most likely (e.g., smallest weight).
    We use the CDF of Pareto to assign probabilities, and then convert to exact Fractions
    using limit_denominator to ensure they sum to exactly 1.
    """
    n = len(items)
    if n == 0:
        return {}

    # We'll use float for the initial shape curve, then normalize and convert to Fraction.
    # We assume x_m = 1. We sample at x = 1, 2, ..., n
    probs_float = []
    alpha = shape_parameter_approx
    for i in range(1, n + 1):
        # PDF proportional to 1 / x^(alpha + 1)
        probs_float.append(1.0 / (i ** (alpha + 1)))

    sum_probs = sum(probs_float)
    probs_float = [p / sum_probs for p in probs_float]

    # Convert to fractions and fix rounding so it sums to exactly 1
    dist = {}
    remaining_prob = Fraction(1)
    for i in range(n - 1):
        f = Fraction(probs_float[i]).limit_denominator(10000)
        # Cap if it exceeds remaining
        if f > remaining_prob:
            f = remaining_prob
        dist[items[i]] = f
        remaining_prob -= f

    dist[items[-1]] = remaining_prob

    return dist
