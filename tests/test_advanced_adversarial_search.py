import pytest
from src.advanced_adversarial_search import AdvancedAdversarialSearch

def test_adv_search_initialization():
    """Verify adversarial search engine initializes properly."""
    engine = AdvancedAdversarialSearch(population_size=10, n_items=5, max_generations=1, n_dims=2)
    assert engine.population_size == 10
    assert engine.n_dims == 2

def test_adv_search_basic_run():
    """Verify adversarial search engine can run 1 generation without crashing."""
    engine = AdvancedAdversarialSearch(population_size=10, n_items=5, max_generations=1, n_dims=2)
    best_cr, seq = engine.run_differential_evolution()

    assert best_cr >= 0.0
    assert len(seq) == 5
    assert hasattr(seq[0], "weights")
