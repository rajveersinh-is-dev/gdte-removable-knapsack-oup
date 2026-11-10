from fractions import Fraction
import pytest
from src.vector_exact_models import ExactVectorItem
from src.exact_mdp_vector import AugmentedVectorState, VectorKnapsackMDP
from src.exact_mdp_core import BackwardInductionEngine

def test_exact_vector_mdp_caching():
    capacities = [Fraction(1), Fraction(1), Fraction(1)]

    item1 = ExactVectorItem(1, (Fraction(1, 2), Fraction(1, 2), Fraction(1, 2)), Fraction(2))
    item2 = ExactVectorItem(2, (Fraction(1, 2), Fraction(1, 2), Fraction(1, 2)), Fraction(2))
    item3 = ExactVectorItem(3, (Fraction(1), Fraction(1), Fraction(1)), Fraction(10))

    dist0 = {item1: Fraction(1)}
    dist1 = {
        item2: Fraction(1, 2),
        item3: Fraction(1, 2)
    }

    mdp = VectorKnapsackMDP(capacities, [dist0, dist1], gamma=Fraction(0))

    assert len(mdp.action_cache.lru_cache) == 0

    engine = BackwardInductionEngine(mdp, horizon=mdp.horizon)
    init_state = AugmentedVectorState((), item1)
    engine.solve([init_state])

    val = engine.get_optimal_value(init_state)

    assert val == Fraction(7)

    # Assert that the cache has been populated.
    assert len(mdp.action_cache.lru_cache) > 0

    # Ensure cache is functional for subsequent calls
    cached_val = engine.get_optimal_value(init_state)
    assert cached_val == Fraction(7)
