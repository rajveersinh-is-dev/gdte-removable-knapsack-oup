"""
Unit tests for exact MDP distribution generators.
"""

from fractions import Fraction
import pytest
from src.exact_mdp_distributions import (
    generate_exact_uniform_distribution,
    generate_exact_bimodal_distribution,
    generate_exact_pareto_distribution
)

def test_uniform_distribution():
    items = ["A", "B", "C"]
    dist = generate_exact_uniform_distribution(items)

    assert sum(dist.values()) == Fraction(1)
    for k, v in dist.items():
        assert v == Fraction(1, 3)

def test_bimodal_distribution():
    small = ["A", "B"]
    large = ["C"]

    dist = generate_exact_bimodal_distribution(small, large, prob_small=Fraction(3, 4))

    assert sum(dist.values()) == Fraction(1)
    assert dist["A"] == Fraction(3, 8)
    assert dist["B"] == Fraction(3, 8)
    assert dist["C"] == Fraction(1, 4)

def test_pareto_distribution():
    items = ["A", "B", "C", "D"]
    dist = generate_exact_pareto_distribution(items)

    assert sum(dist.values()) == Fraction(1)

    # Pareto is monotonically decreasing
    assert dist["A"] > dist["B"]
    assert dist["B"] > dist["C"]
    assert dist["C"] > dist["D"]
