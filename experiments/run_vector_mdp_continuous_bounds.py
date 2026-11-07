"""
Experimental script comparing GDTE against exact continuous boundaries
using Exact MDP for multi-dimensional knapsacks.
"""

import sys
import os
import json
from fractions import Fraction

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.vector_exact_models import ExactVectorItem
from src.vector_exact_gdte import ExactVectorGuardedDualThresholdEviction
from src.exact_mdp_vector import AugmentedVectorState, VectorKnapsackMDP
from src.exact_mdp_core import BackwardInductionEngine
from src.exact_mdp_continuous_approximations import discretize_continuous_pareto, discretize_continuous_uniform

def run_continuous_bounds_experiment():
    print("Running Vector MDP Continuous Bounds Experiment...")

    # 2D Knapsack
    capacities = [Fraction(1), Fraction(1)]
    gamma = Fraction(0)

    # Generate items
    items_step0 = [
        ExactVectorItem(1, (Fraction(1, 2), Fraction(1, 4)), Fraction(2)),
        ExactVectorItem(2, (Fraction(1, 4), Fraction(1, 2)), Fraction(2))
    ]

    items_step1 = [
        ExactVectorItem(3, (Fraction(1, 10), Fraction(1, 10)), Fraction(5)),
        ExactVectorItem(4, (Fraction(4, 5), Fraction(4, 5)), Fraction(1))
    ]

    # Discretize continuous probabilities
    # Step 0: Uniform
    dist0 = discretize_continuous_uniform(items_step0, None, None)

    # Step 1: Pareto, sorted by density (value / sum(weights))
    dist1 = discretize_continuous_pareto(
        items_step1,
        sort_key_func=lambda x: -float(x.value) / max(1e-9, float(sum(x.weights)))
    )

    # Solve MDP for true expected optimal
    mdp = VectorKnapsackMDP(capacities, [dist0, dist1], gamma=gamma)
    engine = BackwardInductionEngine(mdp, horizon=mdp.horizon)

    # Since we don't have a single starting item with prob 1, we start from an empty state
    # Wait, MDP engine starts from initial_states. We can create a dummy state and add a step.
    # Alternatively, we can just run the engine from all possible first states and take expectation.

    # Let's adjust distributions so step 0 is dummy, step 1 is dist0, step 2 is dist1
    dummy_item = ExactVectorItem(0, (Fraction(0), Fraction(0)), Fraction(0))
    dist_dummy = {dummy_item: Fraction(1)}

    mdp = VectorKnapsackMDP(capacities, [dist_dummy, dist0, dist1], gamma=gamma)
    engine = BackwardInductionEngine(mdp, horizon=mdp.horizon)
    init_state = AugmentedVectorState((), dummy_item)
    engine.solve([init_state])
    opt_expected_val = engine.get_optimal_value(init_state)

    print(f"MDP Optimal Expected Value: {float(opt_expected_val):.4f}")

    # Evaluate GDTE over all paths
    gdte_expected_val = Fraction(0)

    # Prediction: Just use 1.0 for all duals
    pred_duals = [Fraction(1), Fraction(1)]

    # Paths are combinations of items from each step
    for it0, p0 in dist0.items():
        for it1, p1 in dist1.items():
            path = [it0, it1]
            prob = p0 * p1
            gdte = ExactVectorGuardedDualThresholdEviction(capacities, pred_duals, gamma=gamma)
            state = gdte.process_sequence(path)
            gdte_expected_val += prob * state.net_value

    print(f"GDTE Expected Value: {float(gdte_expected_val):.4f}")

    if gdte_expected_val > 0:
        cr = opt_expected_val / gdte_expected_val
    else:
        cr = Fraction(999999)

    print(f"Expected CR: {float(cr):.4f}")

    payload = {
        "capacities": [float(c) for c in capacities],
        "gamma": float(gamma),
        "opt_expected_val": float(opt_expected_val),
        "gdte_expected_val": float(gdte_expected_val),
        "expected_cr": float(cr)
    }

    os.makedirs("results", exist_ok=True)
    with open("results/vector_mdp_continuous_bounds.json", "w") as f:
        json.dump(payload, f, indent=2)

if __name__ == "__main__":
    run_continuous_bounds_experiment()
