"""
Benchmarks GDTE and baselines on adversarial traces designed to trigger worst-case evictions.
"""

import sys
import os
import json
import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.adversarial_trace_generator import generate_adversarial_trace
from src.vector_adversarial_trace_generator import generate_vector_adversarial_trace
from src.gdte import GuardedDualThresholdEviction
from src.vector_gdte import VectorGuardedDualThresholdEviction
from src.baselines import GreedyNoEviction
from src.vector_baselines import VectorGreedyNoEviction
from src.models import solve_fractional_knapsack_opt
from src.vector_models import solve_fractional_vector_knapsack_opt

def run_scalar_adversarial():
    print("Running Scalar Adversarial Benchmark...")
    trace = generate_adversarial_trace(n_items=200)
    opt_val, true_theta, _ = solve_fractional_knapsack_opt(trace, 1.0)

    gdte = GuardedDualThresholdEviction(1.0, true_theta)
    gdte_state = gdte.process_sequence(trace)
    gdte_cr = opt_val / max(1e-9, gdte_state.net_value)

    greedy = GreedyNoEviction(1.0)
    greedy_state = greedy.process_sequence(trace)
    greedy_cr = opt_val / max(1e-9, greedy_state.net_value)

    print(f"  Scalar GDTE CR: {gdte_cr:.3f}")
    print(f"  Scalar Greedy CR: {greedy_cr:.3f}")

    return {"gdte_cr": gdte_cr, "greedy_cr": greedy_cr}

def run_vector_adversarial():
    print("Running Vector Adversarial Benchmark (3D)...")
    trace = generate_vector_adversarial_trace(n_items=200, n_dims=3)
    caps = np.array([1.0, 1.0, 1.0])

    opt_val, true_duals, _ = solve_fractional_vector_knapsack_opt(trace, caps)

    gdte = VectorGuardedDualThresholdEviction(caps, true_duals)
    gdte_state = gdte.process_sequence(trace)
    gdte_cr = opt_val / max(1e-9, gdte_state.net_value)

    greedy = VectorGreedyNoEviction(caps)
    greedy_state = greedy.process_sequence(trace)
    greedy_cr = opt_val / max(1e-9, greedy_state.net_value)

    print(f"  Vector GDTE CR: {gdte_cr:.3f}")
    print(f"  Vector Greedy CR: {greedy_cr:.3f}")

    return {"gdte_cr": gdte_cr, "greedy_cr": greedy_cr}

if __name__ == "__main__":
    os.makedirs("results", exist_ok=True)

    results = {
        "scalar_adversarial": run_scalar_adversarial(),
        "vector_adversarial": run_vector_adversarial()
    }

    with open("results/adversarial_shift_benchmarks.json", "w") as f:
        json.dump(results, f, indent=2)

    print("\n[SUCCESS] Adversarial benchmarks completed and saved.")
