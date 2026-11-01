"""
Unit tests for 1D Scalar Knapsack MDP.
"""

from fractions import Fraction
import pytest
from src.exact_models import ExactItem
from src.exact_mdp_scalar import AugmentedScalarState, ScalarKnapsackMDP, KnapsackAction
from src.exact_mdp_core import BackwardInductionEngine

def test_scalar_mdp_basic():
    # Capacity = 1
    capacity = Fraction(1)

    # 2 items
    item1 = ExactItem(1, Fraction(1), Fraction(2))
    item2 = ExactItem(2, Fraction(1), Fraction(3))

    # Distributions for 2 steps.
    # Step 0: item1 arrives with prob 1.
    dist0 = {item1: Fraction(1)}
    # Step 1: item2 arrives with prob 1.
    dist1 = {item2: Fraction(1)}

    mdp = ScalarKnapsackMDP(capacity, [dist0, dist1], gamma=Fraction(0))
    engine = BackwardInductionEngine(mdp, horizon=mdp.horizon)

    init_state = AugmentedScalarState((), item1)
    engine.solve([init_state])

    val = engine.get_optimal_value(init_state)

    # Optimal action: accept item1, then evict item1 for item2.
    # Reward step 0: 2
    # Reward step 1: 3 - 2 = 1
    # Total = 3
    assert val == Fraction(3)

def test_scalar_mdp_with_gamma():
    # Capacity = 1
    capacity = Fraction(1)

    # 2 items
    item1 = ExactItem(1, Fraction(1), Fraction(2))
    item2 = ExactItem(2, Fraction(1), Fraction(3))

    dist0 = {item1: Fraction(1)}
    dist1 = {item2: Fraction(1)}

    # gamma = 0.5. Evicting item1 costs 0.5 * 2 = 1.
    # Reward step 0: 2
    # Reward step 1: 3 - (1 + 0.5)*2 = 3 - 3 = 0.
    # Total = 2.
    # So both accepting 1 then 2, OR just accepting 2, give 0 vs 2 ?
    # If we reject 1, wait for 2.
    # Wait, the engine gets total expected reward.
    # Policy A: accept 1, evict for 2. Value = 2 + 0 = 2.
    # Policy B: reject 1, accept 2. Value = 0 + 3 = 3.
    # Optimal value should be 3.
    mdp = ScalarKnapsackMDP(capacity, [dist0, dist1], gamma=Fraction(1, 2))
    engine = BackwardInductionEngine(mdp, horizon=mdp.horizon)

    init_state = AugmentedScalarState((), item1)
    engine.solve([init_state])

    val = engine.get_optimal_value(init_state)
    assert val == Fraction(3)
