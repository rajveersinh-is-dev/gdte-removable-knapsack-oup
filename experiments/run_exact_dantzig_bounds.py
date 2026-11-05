"""
Exact Dantzig Bounds Experiment

Evaluates Dantzig bounds against exact offline optimal (via branch-and-bound)
using pure rational arithmetic across generated sequences. Outputs markdown report.
"""

import sys
import os
import random
from fractions import Fraction

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.exact_models import ExactItem
from src.vector_exact_models import ExactVectorItem
from src.exact_dantzig_verifier import compute_exact_scalar_dantzig_bound
from src.vector_exact_dantzig_verifier import compute_exact_multidimensional_dantzig_bound
from src.branch_and_bound import solve_bb_exact_scalar, solve_bb_exact_vector


def generate_exact_scalar_sequence(n: int, seed: int) -> list[ExactItem]:
    rng = random.Random(seed)
    items = []
    for i in range(1, n + 1):
        w = Fraction(rng.randint(1, 100), 100)
        v = Fraction(rng.randint(1, 100), 100)
        items.append(ExactItem(i, w, v))
    return items


def generate_exact_vector_sequence(n: int, dims: int, seed: int) -> list[ExactVectorItem]:
    rng = random.Random(seed)
    items = []
    for i in range(1, n + 1):
        weights = [Fraction(rng.randint(1, 100), 100) for _ in range(dims)]
        v = Fraction(rng.randint(1, 100), 100)
        items.append(ExactVectorItem(i, weights, v))
    return items


def run_exact_dantzig_experiments():
    os.makedirs("results", exist_ok=True)
    report_path = "results/exact_dantzig_bounds.md"

    with open(report_path, "w") as f:
        f.write("# Exact Dantzig Bounds Verification Report\n\n")
        f.write("This report validates the exact rational arithmetic Dantzig bounds against the exact optimal offline values derived via rational Branch-and-Bound.\n\n")

        # Scalar experiments
        f.write("## 1. Scalar Exact Knapsack Bounds\n\n")
        f.write("| Instance | Items | Capacity | Exact Optimal (BB) | Exact Dantzig Bound | Bound Ratio (Bound/Opt) |\n")
        f.write("| :--- | :---: | :---: | :---: | :---: | :---: |\n")

        for i in range(1, 6):
            items = generate_exact_scalar_sequence(10, seed=42 + i)
            cap = Fraction(5, 2)  # 2.5

            opt = solve_bb_exact_scalar(items, cap)
            bound = compute_exact_scalar_dantzig_bound(items, cap)

            ratio = float(bound / opt) if opt > 0 else 1.0

            f.write(f"| {i} | 10 | {cap} | {opt} ({float(opt):.4f}) | {bound} ({float(bound):.4f}) | {ratio:.4f} |\n")

        # Vector experiments
        f.write("\n## 2. Multi-Dimensional Exact Knapsack Bounds (2D)\n\n")
        f.write("| Instance | Items | Capacities | Exact Optimal (BB) | Exact Dantzig Bound | Bound Ratio (Bound/Opt) |\n")
        f.write("| :--- | :---: | :---: | :---: | :---: | :---: |\n")

        for i in range(1, 6):
            items = generate_exact_vector_sequence(10, dims=2, seed=142 + i)
            caps = [Fraction(2), Fraction(2)]

            opt = solve_bb_exact_vector(items, caps)
            bound = compute_exact_multidimensional_dantzig_bound(items, caps)

            ratio = float(bound / opt) if opt > 0 else 1.0

            caps_str = f"[{caps[0]}, {caps[1]}]"
            f.write(f"| {i} | 10 | {caps_str} | {opt} ({float(opt):.4f}) | {bound} ({float(bound):.4f}) | {ratio:.4f} |\n")

    print(f"Exact Dantzig bounds experiment completed. Report saved to {report_path}")

if __name__ == "__main__":
    run_exact_dantzig_experiments()
