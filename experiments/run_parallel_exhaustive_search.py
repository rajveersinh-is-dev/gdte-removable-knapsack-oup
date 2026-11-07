"""
Executable Benchmark Script: Parallel Exhaustive Enumeration Search

This script demonstrates horizontal scaling for mapping exact worst-case bounds
over dimensions that would otherwise bottleneck on single-thread execution.
"""

import sys
import os
import json
import time
from fractions import Fraction

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.parallel_vector_exhaustive_search import ParallelVectorExhaustiveSearch

def run_parallel_exhaustive_benchmark():
    print("Running Parallel Vector Exhaustive Search Benchmark...")

    n_dims = 3
    caps = [Fraction(1) for _ in range(n_dims)]
    max_items = 2 # Keeping it intentionally small for the CI

    search = ParallelVectorExhaustiveSearch(n_dims=n_dims, capacities=caps)

    start = time.perf_counter()
    worst_cr, worst_seq = search.find_worst_case_cr_parallel(max_items=max_items, gamma=Fraction(0))
    duration = time.perf_counter() - start

    print(f"\n--- Parallel Exhaustive Search Results ({n_dims}D, Max Items: {max_items}) ---")
    print(f"Worst Case Competitive Ratio: {float(worst_cr)}")
    print(f"Execution Time: {duration:.4f}s using {search.num_processes} processes")
    print("Worst Case Sequence:")
    for it in worst_seq:
        weights = [float(w) for w in it.weights]
        print(f"  Item {it.item_id}: W={weights}, V={float(it.value)}")

    payload = {
        "n_dims": n_dims,
        "max_items": max_items,
        "worst_cr": float(worst_cr),
        "worst_sequence": [
            {
                "id": it.item_id,
                "weights": [float(w) for w in it.weights],
                "value": float(it.value)
            } for it in worst_seq
        ],
        "duration_s": float(duration)
    }

    os.makedirs("results", exist_ok=True)
    with open("results/parallel_exhaustive_search.json", "w") as f:
        json.dump(payload, f, indent=2)

if __name__ == "__main__":
    run_parallel_exhaustive_benchmark()
