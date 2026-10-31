"""
Executable Verification Script: Numerical Validation

This script empirically maps strict floating-point accumulation rounding
errors against exact rational solvers using ill-conditioned traces.
"""

import sys
import os
import json

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.numerical_validation import NumericalValidator

def run_numerical_validation():
    print("Running Numerical Validation for Float Accumulation...")

    validator = NumericalValidator(capacity=1.0)

    results = []

    # Test across varying numbers of micro items
    for n_micro in [2, 5, 10, 50, 100]:
        items_float, items_exact = validator.generate_ill_conditioned_trace(n_micro)

        diverged = validator.compare_exact_vs_float(items_float, items_exact)

        results.append({
            "n_micro_items": n_micro,
            "total_items": len(items_float),
            "divergence_observed": diverged
        })

        print(f"Trace (N={len(items_float)}): Divergence Observed = {diverged}")

    os.makedirs("results", exist_ok=True)
    with open("results/numerical_validation.json", "w") as f:
        json.dump(results, f, indent=2)

    md = "# Numerical Validation (Float vs Exact)\n\n"
    md += "This experiment crafts ill-conditioned workloads where the sum of items slightly exceeds capacity by exactly $10^{-14}$.\n"
    md += "Due to the $10^{-12}$ float padding used in the baseline algorithms, float64 implementations will incorrectly accept the item, while Exact implementations correctly reject it.\n\n"
    md += "| N Micro Items | Total Trace Length | Divergence Observed |\n"
    md += "| :---: | :---: | :---: |\n"
    for r in results:
        md += f"| {r['n_micro_items']} | {r['total_items']} | **{r['divergence_observed']}** |\n"

    with open("results/numerical_validation.md", "w") as f:
        f.write(md)

    print("\nResults saved to results/numerical_validation.md")

if __name__ == "__main__":
    run_numerical_validation()
