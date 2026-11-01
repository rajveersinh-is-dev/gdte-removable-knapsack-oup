"""
Experimental pipeline comparing GDTE performance against True Optimal Expected bounds using MDP.

Uses the Exact MDP Subsystem to generate the absolute best expected competitive ratio
on small stochastic sequences, and compares GDTE against it.
"""

import sys
import os
import json
from fractions import Fraction

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.exact_models import ExactItem
from src.exact_gdte import ExactGuardedDualThresholdEviction
from src.exact_mdp_scalar import AugmentedScalarState, ScalarKnapsackMDP
from src.exact_mdp_core import BackwardInductionEngine

def run_expected_bounds():
    print("Running Expected Value MDP Bounds Experiment...")

    capacity = Fraction(1)
    gamma = Fraction(0)

    # 2 items
    item1 = ExactItem(1, Fraction(1), Fraction(1))
    item2 = ExactItem(2, Fraction(1), Fraction(2))

    # Distributions
    # Step 0: item1 always
    dist0 = {item1: Fraction(1)}
    # Step 1: item1 with prob 0.5, item2 with prob 0.5
    dist1 = {
        item1: Fraction(1, 2),
        item2: Fraction(1, 2)
    }

    # True Optimal Expected via MDP
    mdp = ScalarKnapsackMDP(capacity, [dist0, dist1], gamma=gamma)
    engine = BackwardInductionEngine(mdp, horizon=mdp.horizon)
    init_state = AugmentedScalarState((), item1)
    engine.solve([init_state])
    opt_expected_val = engine.get_optimal_value(init_state)

    print(f"Optimal Expected Value via MDP: {float(opt_expected_val)}")

    # GDTE Expected value:
    # We must simulate GDTE on all paths.
    paths = [
        ([item1, item1], Fraction(1) * Fraction(1, 2)),
        ([item1, item2], Fraction(1) * Fraction(1, 2))
    ]

    gdte_expected_val = Fraction(0)
    for seq, prob in paths:
        # Assuming perfect prediction for the expected clearing price?
        # True expected optimal is 1.5. So clearing price could be 1.5.
        gdte = ExactGuardedDualThresholdEviction(capacity, Fraction(3, 2), gamma=gamma)
        state = gdte.process_sequence(seq)
        gdte_expected_val += prob * state.net_value

    print(f"GDTE Expected Value: {float(gdte_expected_val)}")
    print(f"Expected Competitive Ratio: {float(opt_expected_val / gdte_expected_val)}")

    payload = {
        "capacity": float(capacity),
        "gamma": float(gamma),
        "opt_expected_val": float(opt_expected_val),
        "gdte_expected_val": float(gdte_expected_val),
        "expected_cr": float(opt_expected_val / gdte_expected_val)
    }

    os.makedirs("results", exist_ok=True)
    with open("results/mdp_expected_bounds.json", "w") as f:
        json.dump(payload, f, indent=2)

    print("\nResults saved to results/mdp_expected_bounds.json")

if __name__ == "__main__":
    run_expected_bounds()
