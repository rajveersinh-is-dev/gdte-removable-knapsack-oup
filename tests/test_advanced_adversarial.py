"""
Tests for Advanced Adversarial Search engine to ensure genetic operators
preserve data invariants and boundaries.
"""

import pytest
import numpy as np
from src.advanced_adversarial_search import AdvancedAdversarialSearch
from src.vector_models import VectorItem


def test_advanced_adversarial_search_initialization():
    search = AdvancedAdversarialSearch(population_size=10, n_items=5, max_generations=2, n_dims=2)
    assert search.population_size == 10
    assert search.n_items == 5
    assert search.max_generations == 2
    assert search.n_dims == 2

def test_advanced_adversarial_search_vector_conversion():
    search = AdvancedAdversarialSearch(population_size=10, n_items=2, max_generations=2, n_dims=2)

    original = [
        VectorItem(1, np.array([0.1, 0.2]), 5.0),
        VectorItem(2, np.array([0.3, 0.4]), 10.0)
    ]

    vec = search._to_vector(original)

    assert len(vec) == 2 * (2 + 1)
    assert np.allclose(vec, [0.1, 0.2, 5.0, 0.3, 0.4, 10.0])

    restored = search._from_vector(vec)

    assert len(restored) == 2
    assert restored[0].item_id == 1
    assert np.allclose(restored[0].weights, [0.1, 0.2])
    assert restored[0].value == 5.0

    assert restored[1].item_id == 2
    assert np.allclose(restored[1].weights, [0.3, 0.4])
    assert restored[1].value == 10.0

def test_advanced_adversarial_search_mutation_bounds():
    search = AdvancedAdversarialSearch(population_size=10, n_items=2, max_generations=2, n_dims=2)

    # Intentionally out of bounds vector
    vec = np.array([-1.0, 5.0, -10.0, 0.5, 0.5, 0.0])
    restored = search._from_vector(vec)

    assert restored[0].weights[0] == 0.001 # Clipped
    assert restored[0].weights[1] == 1.0   # Clipped
    assert restored[0].value == 0.001      # Clipped

    assert restored[1].weights[0] == 0.5
    assert restored[1].weights[1] == 0.5
    assert restored[1].value == 0.001      # Clipped

def test_run_differential_evolution_minimal():
    # Fast test just to ensure it runs without crashing
    search = AdvancedAdversarialSearch(population_size=10, n_items=3, max_generations=2, n_dims=2)
    best_cr, best_seq = search.run_differential_evolution()

    assert best_cr >= 1.0
    assert len(best_seq) == 3
