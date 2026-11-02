"""
Experiment script to evaluate float and exact solvers against boundary stress traces.
"""

import sys
import os
import json
import numpy as np
from fractions import Fraction

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.vector_stress_generators import (
    generate_hyperplane_boundary_trace,
    generate_epsilon_overflow_trace,
    generate_orthogonal_locking_trace,
    generate_cyclic_eviction_trace
)
from src.vector_exact_models import solve_exact_fractional_vector_knapsack_opt
from src.vector_models import solve_fractional_vector_knapsack_opt
from src.vector_gdte import VectorGuardedDualThresholdEviction
from src.exact_stress_generators import generate_exact_hyperplane_boundary_trace

def run_stress_benchmarks():
    print("Running Vector Boundary Stress Benchmarks...")

    n_dims = 2
    caps_float = np.ones(n_dims)
    gamma = 0.05

    results = {}

    # 1. Float Epsilon Overflow
    trace = generate_epsilon_overflow_trace(n_dims=n_dims, capacity=1.0)
    opt_val, true_duals, _ = solve_fractional_vector_knapsack_opt(trace, caps_float)
    gdte = VectorGuardedDualThresholdEviction(caps_float, true_duals, gamma=gamma)
    st = gdte.process_sequence(trace)

    results["epsilon_overflow"] = {
        "opt_val": float(opt_val),
        "gdte_net_value": float(st.net_value),
        "cr": float(opt_val / max(1e-9, st.net_value))
    }
    print(f"Epsilon Overflow Trace CR: {results['epsilon_overflow']['cr']:.4f}")

    # 2. Float Orthogonal Locking
    trace = generate_orthogonal_locking_trace(n_dims=n_dims, capacity=1.0)
    opt_val, true_duals, _ = solve_fractional_vector_knapsack_opt(trace, caps_float)
    gdte = VectorGuardedDualThresholdEviction(caps_float, true_duals, gamma=gamma)
    st = gdte.process_sequence(trace)

    results["orthogonal_locking"] = {
        "opt_val": float(opt_val),
        "gdte_net_value": float(st.net_value),
        "cr": float(opt_val / max(1e-9, st.net_value))
    }
    print(f"Orthogonal Locking Trace CR: {results['orthogonal_locking']['cr']:.4f}")

    # 3. Float Cyclic Eviction
    trace = generate_cyclic_eviction_trace(n_dims=n_dims, capacity=1.0, n_cycles=4)
    opt_val, true_duals, _ = solve_fractional_vector_knapsack_opt(trace, caps_float)
    gdte = VectorGuardedDualThresholdEviction(caps_float, true_duals, gamma=gamma)
    st = gdte.process_sequence(trace)

    results["cyclic_eviction"] = {
        "opt_val": float(opt_val),
        "gdte_net_value": float(st.net_value),
        "cr": float(opt_val / max(1e-9, st.net_value))
    }
    print(f"Cyclic Eviction Trace CR: {results['cyclic_eviction']['cr']:.4f}")

    os.makedirs("results", exist_ok=True)
    with open("results/boundary_stress_benchmarks.json", "w") as f:
        json.dump(results, f, indent=2)

    # Generate Markdown Table
    md = "# Boundary Stress Benchmark Results\n\n"
    md += "| Trace Type | OPT Value | GDTE Net Value | Competitive Ratio |\n"
    md += "| :--- | :---: | :---: | :---: |\n"
    for k, v in results.items():
        md += f"| {k} | {v['opt_val']:.4f} | {v['gdte_net_value']:.4f} | {v['cr']:.4f} |\n"

    with open("results/boundary_stress_benchmarks.md", "w") as f:
        f.write(md)

    print("\nResults saved to results/boundary_stress_benchmarks.md")

if __name__ == "__main__":
    run_stress_benchmarks()
