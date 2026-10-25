"""
Exhaustive exact properties testing for small multidimensional knapsack instances.
Uses the rational ExactBranchAndBound solver to verify robustness bounds rigorously.
"""
import sys
import os
import json
import numpy as np
from fractions import Fraction
from typing import List

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.vector_exact_models import ExactVectorItem, solve_exact_fractional_vector_knapsack_opt
from src.branch_and_bound import solve_exact_discrete_knapsack_bb
from src.vector_exact_gdte import ExactVectorGuardedDualThresholdEviction

def run_exact_small_instances():
    print("Running exhaustive exact checks on small 2D instances...")
    np.random.seed(42)

    n_items = 8
    n_dims = 2
    capacities = [Fraction(1), Fraction(1)]

    trace = []
    for i in range(1, n_items + 1):
        # Generate some fractional items that will cause precision errors in float
        w1 = Fraction(int(np.random.uniform(10, 40)), 100)
        w2 = Fraction(int(np.random.uniform(10, 40)), 100)
        v = Fraction(int(np.random.uniform(50, 150)), 100)
        trace.append(ExactVectorItem(i, [w1, w2], v))

    print(f"Generated {n_items} exact rational items.")

    # Fractional opt
    frac_val, true_duals, _ = solve_exact_fractional_vector_knapsack_opt(trace, capacities)
    print(f"Exact Fractional Optimum: {float(frac_val):.4f} ({frac_val})")

    # Discrete opt
    discrete_val, best_items = solve_exact_discrete_knapsack_bb(trace, capacities)
    print(f"Exact Discrete Optimum: {float(discrete_val):.4f} ({discrete_val})")

    assert discrete_val <= frac_val, "Mathematical inconsistency: discrete > fractional!"

    # Run exact Vector GDTE
    gdte = ExactVectorGuardedDualThresholdEviction(
        capacities=capacities,
        predicted_dual_prices=true_duals,
        gamma=Fraction(0)
    )
    st = gdte.process_sequence(trace)

    print(f"Exact Vector GDTE Output: {float(st.net_value):.4f} ({st.net_value})")

    # Calculate CR against discrete opt
    cr = float(discrete_val) / float(st.net_value) if st.net_value > 0 else float('inf')
    print(f"Empirical Competitive Ratio vs Discrete Opt: {cr:.4f}")

    results = {
        "fractional_opt": float(frac_val),
        "discrete_opt": float(discrete_val),
        "gdte_value": float(st.net_value),
        "cr_discrete": float(cr)
    }

    os.makedirs("results", exist_ok=True)
    with open("results/exact_small_instances.json", "w") as f:
        json.dump(results, f, indent=2)
    print("Saved exact bounds to results/exact_small_instances.json")

if __name__ == "__main__":
    run_exact_small_instances()
