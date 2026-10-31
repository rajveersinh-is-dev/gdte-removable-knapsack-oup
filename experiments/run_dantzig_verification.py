"""
Executable Verification Script: Multi-Dimensional Dantzig Verifier

This script benchmarks the Multi-Dimensional Dantzig greedy upper bound
against the exact Branch-and-Bound solvers to evaluate bound tightness
and execution speed.
"""

import sys
import os
import time
import json
import random
from fractions import Fraction
import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.branch_and_bound import solve_bb_exact_vector
from src.vector_exact_models import ExactVectorItem
from src.vector_dantzig_verifier import compute_multidimensional_dantzig_bound


def generate_exact_vector_trace(n_items: int, n_dims: int, seed: int = 42) -> list[ExactVectorItem]:
    """Generates a random instance of ExactVectorItems."""
    rng = np.random.default_rng(seed)
    items = []
    for i in range(1, n_items + 1):
        weights = []
        for _ in range(n_dims):
            w = Fraction(str(round(rng.uniform(0.05, 0.3), 2)))
            weights.append(w)
        v = Fraction(str(round(rng.uniform(0.5, 2.0), 2)))
        items.append(ExactVectorItem(i, weights, v))
    return items


def run_dantzig_verification():
    print("=== Running Multi-Dimensional Dantzig Verifier Benchmarks ===")

    # Dimensions to test
    dimensions = [2, 3, 5]
    n_items = 15  # Keep small enough for Branch and Bound to finish in reasonable time

    results = {}

    for d in dimensions:
        print(f"\n[Evaluating Dimension d = {d}]")

        items = generate_exact_vector_trace(n_items=n_items, n_dims=d, seed=42+d)
        capacities = [Fraction(1) for _ in range(d)]

        # 1. Exact Branch and Bound execution
        print("  Running Exact B&B Solver...")
        t0 = time.time()
        exact_bb_val = solve_bb_exact_vector(items, capacities)
        t1 = time.time()
        bb_time = t1 - t0

        # 2. Dantzig Verifier execution
        print("  Running Dantzig Bound Verifier...")
        t0 = time.time()
        dantzig_bound = compute_multidimensional_dantzig_bound(items, capacities)
        t1 = time.time()
        dantzig_time = t1 - t0

        gap = float(dantzig_bound) - float(exact_bb_val)
        speedup = bb_time / max(1e-9, dantzig_time)

        print(f"  Exact B&B Value: {float(exact_bb_val):.5f} (Time: {bb_time:.4f}s)")
        print(f"  Dantzig Bound:   {float(dantzig_bound):.5f} (Time: {dantzig_time:.4f}s)")
        print(f"  Gap (Looseness): {gap:.5f}")
        print(f"  Speedup Multiplier: {speedup:.2f}x")

        # Sanity Check
        if dantzig_bound < exact_bb_val:
            print("  [ERROR] Dantzig bound is strictly less than exact discrete optimal. This violates upper bound property!")
            sys.exit(1)

        results[f"d={d}"] = {
            "exact_val_float": float(exact_bb_val),
            "dantzig_val_float": float(dantzig_bound),
            "gap": gap,
            "bb_time": bb_time,
            "dantzig_time": dantzig_time,
            "speedup": speedup
        }

    os.makedirs("results", exist_ok=True)
    with open("results/dantzig_verification.json", "w") as f:
        json.dump(results, f, indent=2)

    # Generate Markdown Table
    table_md = "# Multi-Dimensional Dantzig Verification\n\n"
    table_md += "### Empirical Bound Tightness and Execution Performance\n\n"
    table_md += "| Dimensionality ($d$) | Exact B&B Value | Dantzig Bound | Bound Gap | B&B Time (s) | Dantzig Time (s) | Speedup |\n"
    table_md += "| :---: | :---: | :---: | :---: | :---: | :---: | :---: |\n"

    for d in dimensions:
        key = f"d={d}"
        if key in results:
            res = results[key]
            table_md += f"| {d} | {res['exact_val_float']:.5f} | {res['dantzig_val_float']:.5f} | {res['gap']:.5f} | {res['bb_time']:.4f} | {res['dantzig_time']:.6f} | **{res['speedup']:.2f}x** |\n"

    with open("results/dantzig_verification_table.md", "w") as f:
        f.write(table_md)

    print("\n[SUCCESS] Dantzig Verification Complete. Results saved to results/dantzig_verification.json and results/dantzig_verification_table.md")

if __name__ == "__main__":
    run_dantzig_verification()
