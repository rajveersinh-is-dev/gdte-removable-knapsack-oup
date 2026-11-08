"""
Automated unit tests for MDP Metamorphic framework verification.
"""

from fractions import Fraction
from src.exact_models import ExactItem
from src.vector_exact_models import ExactVectorItem
from src.mdp_metamorphic_engine import MDPMetamorphicVerifier

def test_verify_reward_scaling():
    verifier = MDPMetamorphicVerifier()

    capacity = Fraction(1)
    gamma = Fraction(0)

    # 2 items sequence
    item1 = ExactItem(1, Fraction(1), Fraction(1))
    item2 = ExactItem(2, Fraction(1), Fraction(2))

    dist0 = {item1: Fraction(1)}
    dist1 = {item1: Fraction(1, 2), item2: Fraction(1, 2)}

    base_distributions = [dist0, dist1]

    assert verifier.verify_reward_scaling(capacity, gamma, base_distributions, scale_factor=Fraction(3))
    assert verifier.verify_reward_scaling(capacity, gamma, base_distributions, scale_factor=Fraction(1, 2))

def test_verify_capacity_scaling():
    verifier = MDPMetamorphicVerifier()

    capacity = Fraction(1)
    gamma = Fraction(1, 10)

    item1 = ExactItem(1, Fraction(1, 2), Fraction(1))
    item2 = ExactItem(2, Fraction(3, 4), Fraction(2))

    dist0 = {item1: Fraction(1)}
    dist1 = {item1: Fraction(1, 2), item2: Fraction(1, 2)}

    base_distributions = [dist0, dist1]

    assert verifier.verify_capacity_scaling(capacity, gamma, base_distributions, scale_factor=Fraction(5))
    assert verifier.verify_capacity_scaling(capacity, gamma, base_distributions, scale_factor=Fraction(1, 5))

def test_verify_probability_splitting():
    verifier = MDPMetamorphicVerifier()

    capacity = Fraction(1)
    gamma = Fraction(0)

    item1 = ExactItem(1, Fraction(1), Fraction(1))
    item2 = ExactItem(2, Fraction(1), Fraction(2))

    dist0 = {item1: Fraction(1)}
    dist1 = {item1: Fraction(1, 2), item2: Fraction(1, 2)}

    base_distributions = [dist0, dist1]

    assert verifier.verify_probability_splitting(capacity, gamma, base_distributions)

def test_verify_dimension_permutation():
    verifier = MDPMetamorphicVerifier()

    capacities = [Fraction(1), Fraction(2)]
    gamma = Fraction(0)

    item1 = ExactVectorItem(1, (Fraction(1), Fraction(1)), Fraction(1))
    item2 = ExactVectorItem(2, (Fraction(1), Fraction(2)), Fraction(2))

    dist0 = {item1: Fraction(1)}
    dist1 = {item1: Fraction(1, 2), item2: Fraction(1, 2)}

    base_distributions = [dist0, dist1]

    assert verifier.verify_dimension_permutation(capacities, gamma, base_distributions, permutation=[1, 0])
