"""
Executes the exact multi-dimensional adversarial search to map the
worst-case Competitive Ratio bounds for Vector GDTE.

This provides rigorous empirical evidence regarding the dimensionality curse
in online removable knapsacks under completely exact rational math.
"""

import time
import json
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.vector_advanced_adversarial import ExactVectorAdversarialSearch


def run_adversarial_vector_benchmarks():
    print("=== Mapping Exact Adversarial CR Bounds for Multi-Dimensional Knapsack ===")

    dims_to_test = [1, 2, 3, 5]
    results = {}

    for d in dims_to_test:
        print(f"\n[Running Exact Differential Evolution] Dimension d = {d}...")

        # We use a modest population and generation size because exact arithmetic
        # (especially exact Two-Phase Simplex) is computationally intensive.
        search = ExactVectorAdversarialSearch(
            population_size=10,
            n_items=8,
            max_generations=5,
            n_dims=d
        )

        t0 = time.time()
        best_cr, best_seq = search.run_differential_evolution()
        t1 = time.time()

        # Convert fraction to float for reporting
        cr_float = float(best_cr)

        print(f"Dimension {d}: Discovered Exact Worst-Case CR = {cr_float:.5f} (Time: {t1-t0:.2f}s)")

        results[f"d={d}"] = {
            "best_cr_fraction": str(best_cr),
            "best_cr_float": cr_float,
            "time_seconds": t1 - t0,
            "sequence_size": len(best_seq)
        }

    os.makedirs("results", exist_ok=True)
    with open("results/exact_vector_adversarial_bounds.json", "w") as f:
        json.dump(results, f, indent=2)

    print("\n[SUCCESS] Exact adversarial bounds computed and saved to results/exact_vector_adversarial_bounds.json")

    # Generate Markdown Table
    table_md = "# Exact Vector Knapsack Adversarial Bounds\n\n"
    table_md += "### Discovered Worst-Case Competitive Ratios (Exact Rational Arithmetic)\n\n"
    table_md += "| Dimensionality ($d$) | Worst-Case CR (Float Approx) | Exact Rational CR | Search Time (s) |\n"
    table_md += "| :---: | :---: | :---: | :---: |\n"

    for d in dims_to_test:
        key = f"d={d}"
        if key in results:
            res = results[key]
            table_md += f"| {d} | **{res['best_cr_float']:.5f}** | `{res['best_cr_fraction']}` | {res['time_seconds']:.2f} |\n"

    with open("results/exact_vector_adversarial_bounds.md", "w") as f:
        f.write(table_md)


if __name__ == "__main__":
    run_adversarial_vector_benchmarks()
