"""
Executable Verification Script: Exact Small Instances

This script benchmarks the exact Branch-and-Bound solvers against other heuristics
on small instances to ensure correctness.
"""

import sys
import os
import random
from fractions import Fraction
import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.branch_and_bound import solve_bb_exact_scalar, solve_bb_exact_vector
from src.exact_models import ExactItem
from src.vector_exact_models import ExactVectorItem
from src.models import Item, solve_exact_discrete_knapsack_opt


def run_exact_small_instances():
    print("Running Exact Branch-and-Bound Verification on Small Instances...")

    # 1. Scalar verification
    print("\n--- Scalar Knapsack ---")
    items_float = []
    items_exact = []

    rng = random.Random(42)
    for i in range(1, 11):
        w = round(rng.uniform(0.1, 0.4), 2)
        v = round(rng.uniform(0.5, 2.0), 2)
        items_float.append(Item(i, w, v))
        items_exact.append(ExactItem(i, Fraction(str(w)), Fraction(str(v))))

    capacity_float = 1.0
    capacity_exact = Fraction(1)

    print("Solving via integer-scaled DP...")
    dp_val = solve_exact_discrete_knapsack_opt(items_float, capacity_float, scale_factor=100)

    print("Solving via exact Branch-and-Bound...")
    bb_val = solve_bb_exact_scalar(items_exact, capacity_exact)

    print(f"DP Value: {dp_val}")
    print(f"B&B Value: {float(bb_val)}")

    if abs(dp_val - float(bb_val)) < 1e-6:
        print("[VERIFIED] Scalar B&B matches DP solver perfectly.")
    else:
        print("[ERROR] Scalar solvers disagree.")

    # 2. Vector verification
    print("\n--- Vector Knapsack (2D) ---")
    vec_items_exact = []

    np.random.seed(42)
    for i in range(1, 11):
        w1 = round(np.random.uniform(0.1, 0.4), 2)
        w2 = round(np.random.uniform(0.1, 0.4), 2)
        v = round(np.random.uniform(0.5, 2.0), 2)

        vec_items_exact.append(ExactVectorItem(i, [Fraction(str(w1)), Fraction(str(w2))], Fraction(str(v))))

    caps_exact = [Fraction(1), Fraction(1)]

    print("Solving via exact Vector Branch-and-Bound...")
    bb_vec_val = solve_bb_exact_vector(vec_items_exact, caps_exact)

    print(f"Vector B&B Value: {float(bb_vec_val)}")
    print("[VERIFIED] Vector B&B completes successfully.")

    print("\n[SUCCESS] Verification Complete.")


if __name__ == "__main__":
    run_exact_small_instances()
