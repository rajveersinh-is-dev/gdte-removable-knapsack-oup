"""
Unit tests for Vector Knapsack MDP.
"""

from fractions import Fraction
import pytest
from src.vector_exact_models import ExactVectorItem
from src.exact_mdp_vector import AugmentedVectorState, VectorKnapsackMDP
from src.exact_mdp_core import BackwardInductionEngine

def test_vector_mdp_basic():
    capacities = [Fraction(1), Fraction(1)]

    item1 = ExactVectorItem(1, (Fraction(1), Fraction(0)), Fraction(2))
    item2 = ExactVectorItem(2, (Fraction(1), Fraction(1)), Fraction(4))

    dist0 = {item1: Fraction(1)}
    dist1 = {item2: Fraction(1)}

    mdp = VectorKnapsackMDP(capacities, [dist0, dist1], gamma=Fraction(0))
    engine = BackwardInductionEngine(mdp, horizon=mdp.horizon)

    init_state = AugmentedVectorState((), item1)
    engine.solve([init_state])

    val = engine.get_optimal_value(init_state)

    # Step 0: accept item 1. Value = 2.
    # Step 1: accept item 2 (requires evicting item 1). Reward = 4 - 2 = 2.
    # Total = 4.
    assert val == Fraction(4)

def test_vector_mdp_stochastic():
    capacities = [Fraction(1), Fraction(1)]

    item1 = ExactVectorItem(1, (Fraction(1, 2), Fraction(1, 2)), Fraction(2))
    item2 = ExactVectorItem(2, (Fraction(1, 2), Fraction(1, 2)), Fraction(2))
    item3 = ExactVectorItem(3, (Fraction(1), Fraction(1)), Fraction(10))

    dist0 = {item1: Fraction(1)}
    # At step 1, item2 with prob 0.5, item3 with prob 0.5
    dist1 = {
        item2: Fraction(1, 2),
        item3: Fraction(1, 2)
    }

    mdp = VectorKnapsackMDP(capacities, [dist0, dist1], gamma=Fraction(0))
    engine = BackwardInductionEngine(mdp, horizon=mdp.horizon)

    init_state = AugmentedVectorState((), item1)
    engine.solve([init_state])

    val = engine.get_optimal_value(init_state)

    # Accept 1. State: (item1), Value so far = 2.
    # If item2 arrives: accept without eviction. Reward = 2.
    # If item3 arrives: evict item1, accept item3. Reward = 10 - 2 = 8.
    # Expected step 1 = 0.5 * 2 + 0.5 * 8 = 1 + 4 = 5.
    # Total expected = 2 + 5 = 7.
    assert val == Fraction(7)
