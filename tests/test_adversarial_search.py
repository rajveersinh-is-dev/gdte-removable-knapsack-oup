import pytest
from src.adversarial_search import AdversarialSearch
from src.models import Item

def test_adversarial_search_initialization():
    engine = AdversarialSearch(population_size=10, n_items=5, max_generations=1)
    assert engine.population_size == 10
    assert engine.n_items == 5
    assert engine.max_generations == 1

def test_adversarial_search_run():
    engine = AdversarialSearch(population_size=10, n_items=5, max_generations=2)
    cr, seq = engine.run()
    assert cr > 0
    assert len(seq) == 5
    assert isinstance(seq[0], Item)
