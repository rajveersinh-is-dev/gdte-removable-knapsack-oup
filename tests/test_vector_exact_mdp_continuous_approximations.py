"""
Unit tests for EXACT Multi-Dimensional Continuous Probability Approximations.
Ensures that all fractional conversions are strictly mathematically bounded to a sum of 1.
"""

from fractions import Fraction
from src.vector_exact_mdp_continuous_approximations import (
    discretize_vector_continuous_uniform,
    discretize_vector_continuous_bimodal,
    discretize_vector_continuous_pareto
)
from src.vector_exact_models import ExactVectorItem

def test_vector_continuous_uniform():
    items = [1, 2, 3, 4]
    dist = discretize_vector_continuous_uniform(items)

    assert len(dist) == 4
    total_prob = Fraction(0)
    for k, v in dist.items():
        assert v == Fraction(1, 4)
        total_prob += v

    assert total_prob == Fraction(1)

def test_vector_continuous_bimodal():
    items = [1, 2, 3, 4, 100, 200]

    # 1-4 are small, 100, 200 are large
    dist = discretize_vector_continuous_bimodal(items, lambda x: x < 50, prob_small=Fraction(3, 4))

    assert len(dist) == 6
    total_prob = Fraction(0)
    for k, v in dist.items():
        if k < 50:
            assert v == Fraction(3, 4) / Fraction(4)
        else:
            assert v == Fraction(1, 4) / Fraction(2)
        total_prob += v

    assert total_prob == Fraction(1)

def test_vector_continuous_pareto():
    items = [ExactVectorItem(i, (Fraction(1, i+1), Fraction(2, i+1)), Fraction(1)) for i in range(1, 11)]

    # Sort by the first weight dimension (smallest first)
    dist = discretize_vector_continuous_pareto(items, sort_key_func=lambda x: x.weights[0])

    assert len(dist) == 10
    total_prob = Fraction(0)
    for k, v in dist.items():
        total_prob += v

    assert total_prob == Fraction(1)

    # Check pareto curve is descending (item with smallest weight has highest prob)
    sorted_items = sorted(items, key=lambda x: x.weights[0])
    assert dist[sorted_items[0]] > dist[sorted_items[1]]
    assert dist[sorted_items[1]] > dist[sorted_items[2]]
