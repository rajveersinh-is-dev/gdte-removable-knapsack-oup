"""
Property-based and exact tests for advanced vector adversarial search.

Ensures that the exact multi-dimensional adversarial search can effectively
find high-CR examples without floating point precision issues.
"""

import pytest
from fractions import Fraction
from src.vector_advanced_adversarial import ExactVectorAdversarialSearch
from src.vector_exact_models import ExactVectorItem
from src.vector_exact_gdte import ExactVectorGuardedDualThresholdEviction


def test_exact_vector_adversarial_search_initialization():
    search = ExactVectorAdversarialSearch(population_size=10, n_items=5, max_generations=2, n_dims=3)
    assert len(search.capacities) == 3
    assert search.capacities == [Fraction(1), Fraction(1), Fraction(1)]


def test_exact_vector_random_individual_generation():
    search = ExactVectorAdversarialSearch(population_size=5, n_items=10, max_generations=1, n_dims=2)
    ind = search._generate_random_individual()
    assert len(ind) == 10
    for item in ind:
        assert isinstance(item, ExactVectorItem)
        assert len(item.weights) == 2
        assert isinstance(item.value, Fraction)
        assert item.value > Fraction(0)
        for w in item.weights:
            assert isinstance(w, Fraction)
            assert w > Fraction(0)


def test_exact_vector_to_from_vector():
    search = ExactVectorAdversarialSearch(population_size=5, n_items=2, max_generations=1, n_dims=2)
    ind = search._generate_random_individual()

    vec = search._to_vector(ind)
    assert len(vec) == 2 * (2 + 1) # n_items * (n_dims + 1)

    reconstructed = search._from_vector(vec)
    assert len(reconstructed) == 2
    for orig, recon in zip(ind, reconstructed):
        assert orig.weights == recon.weights
        assert orig.value == recon.value


@pytest.mark.parametrize("seed", list(range(100, 105))) # Run a few small searches
def test_exact_vector_differential_evolution_execution(seed):
    import random
    random.seed(seed)

    search = ExactVectorAdversarialSearch(population_size=5, n_items=3, max_generations=3, n_dims=2)
    best_cr, best_seq = search.run_differential_evolution()

    assert isinstance(best_cr, Fraction)
    assert best_cr >= Fraction(1) # CR is always >= 1 (or 0 if totally empty, but usually >= 1)
    assert len(best_seq) == 3


def test_exact_vector_adversarial_fitness():
    search = ExactVectorAdversarialSearch(population_size=2, n_items=2, max_generations=1, n_dims=2)

    # Manually create a sequence
    it1 = ExactVectorItem(1, [Fraction(1, 2), Fraction(1, 4)], Fraction(10))
    it2 = ExactVectorItem(2, [Fraction(1, 2), Fraction(3, 4)], Fraction(20))

    cr = search._fitness([it1, it2])
    assert isinstance(cr, Fraction)
    assert cr > Fraction(0)
