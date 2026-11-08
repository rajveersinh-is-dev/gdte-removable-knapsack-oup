"""
Script to apply the MDPMetamorphicVerifier evaluating whether expected bounds
produced by exact backward induction remain mathematically rigorous under transformation.
"""

import sys
import os
from fractions import Fraction

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.exact_models import ExactItem
from src.vector_exact_models import ExactVectorItem
from src.mdp_metamorphic_engine import MDPMetamorphicVerifier

def run_mdp_metamorphic_evaluations():
    print("Running Formal MDP Metamorphic Evaluations...")

    verifier = MDPMetamorphicVerifier()

    # Define a shared scalar distribution for tests
    capacity = Fraction(1)
    gamma = Fraction(1, 10)

    item1 = ExactItem(1, Fraction(1, 2), Fraction(1))
    item2 = ExactItem(2, Fraction(3, 4), Fraction(2))

    dist0 = {item1: Fraction(1)}
    dist1 = {item1: Fraction(1, 2), item2: Fraction(1, 2)}
    scalar_distributions = [dist0, dist1]

    # Evaluate Reward Scaling
    scale_factor_reward = Fraction(5, 2)
    success_reward = verifier.verify_reward_scaling(capacity, gamma, scalar_distributions, scale_factor_reward)
    print(f"Reward Scaling Invariant (k={scale_factor_reward}): {'PASS' if success_reward else 'FAIL'}")

    # Evaluate Capacity Scaling
    scale_factor_cap = Fraction(3)
    success_cap = verifier.verify_capacity_scaling(capacity, gamma, scalar_distributions, scale_factor_cap)
    print(f"Capacity/Weight Scaling Invariant (k={scale_factor_cap}): {'PASS' if success_cap else 'FAIL'}")

    # Evaluate Probability Splitting
    success_split = verifier.verify_probability_splitting(capacity, gamma, scalar_distributions)
    print(f"Probability Splitting (p -> p/2, p/2) Invariant: {'PASS' if success_split else 'FAIL'}")

    # Define a shared vector distribution for tests
    capacities = [Fraction(1), Fraction(1)]

    vitem1 = ExactVectorItem(1, (Fraction(1, 2), Fraction(1, 3)), Fraction(1))
    vitem2 = ExactVectorItem(2, (Fraction(3, 4), Fraction(1, 5)), Fraction(2))

    vdist0 = {vitem1: Fraction(1)}
    vdist1 = {vitem1: Fraction(1, 3), vitem2: Fraction(2, 3)}
    vector_distributions = [vdist0, vdist1]

    # Evaluate Dimension Permutation
    permutation = [1, 0]
    success_perm = verifier.verify_dimension_permutation(capacities, gamma, vector_distributions, permutation)
    print(f"Vector Dimension Permutation Invariant {permutation}: {'PASS' if success_perm else 'FAIL'}")

    all_passed = success_reward and success_cap and success_split and success_perm
    if not all_passed:
        print("\nERROR: One or more formal metamorphic properties failed.")
        sys.exit(1)

    print("\nALL MDP METAMORPHIC EVALUATIONS PASSED.")

if __name__ == "__main__":
    run_mdp_metamorphic_evaluations()
