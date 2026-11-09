import pytest
from src.vector_adversarial_search import VectorAdversarialSearch
from src.vector_models import VectorItem

def test_vector_adversarial_search_initialization():
    engine = VectorAdversarialSearch(population_size=10, n_items=5, max_generations=1, n_dims=2)
    assert engine.population_size == 10
    assert engine.n_dims == 2
    assert engine.n_items == 5
    assert engine.max_generations == 1

def test_vector_adversarial_search_run():
    engine = VectorAdversarialSearch(population_size=10, n_items=5, max_generations=2, n_dims=2)
    cr, seq = engine.run()
    assert cr > 0
    assert len(seq) == 5
    assert isinstance(seq[0], VectorItem)
