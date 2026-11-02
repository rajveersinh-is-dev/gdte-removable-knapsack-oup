"""
Experiment script evaluating the DAG-based state merging scaling capability.

Quantifies the reduction in unique traversed paths when finding exact bounds.
"""

import sys
import os
import json
from fractions import Fraction
import time

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.vector_exhaustive_search import VectorExhaustiveSearch
from src.graph_exhaustive_search import GraphExhaustiveSearch

def run_scaling_benchmark():
    print("Running Graph vs Naive Exhaustive Search Scaling Benchmark...")

    n_dims = 2
    caps = [Fraction(1), Fraction(1)]
    gamma = Fraction(0)

    results = []

    # Run for lengths 2 and 3
    for max_items in [2, 3]:
        print(f"\n--- Depth: {max_items} ---")

        # 1. Naive Search
        naive_search = VectorExhaustiveSearch(n_dims=n_dims, capacities=caps)

        t0 = time.time()
        naive_count = sum(1 for _ in naive_search.generate_all_states(max_items))
        t1 = time.time()

        naive_time = t1 - t0
        print(f"Naive Combinatorial Sequences Evaluated: {naive_count} (Time: {naive_time:.4f}s)")

        # 2. Graph Search (with built-in dominance pruning)
        graph_search = GraphExhaustiveSearch(n_dims=n_dims, capacities=caps)

        t0 = time.time()
        pruned_count = sum(1 for _ in graph_search.generate_all_paths(max_items))
        t1 = time.time()

        pruning_time = t1 - t0
        print(f"Graph Search Paths Evaluated (Pruned): {pruned_count} (Time: {pruning_time:.4f}s)")

        # We don't have separate steps anymore
        graph_count = pruned_count
        graph_time = pruning_time

        results.append({
            "max_items": max_items,
            "naive_count": naive_count,
            "naive_time": naive_time,
            "graph_count": graph_count,
            "graph_time": graph_time,
            "pruned_count": pruned_count,
            "pruning_time": pruning_time
        })

    os.makedirs("results", exist_ok=True)
    with open("results/graph_scaling_benchmark.json", "w") as f:
        json.dump(results, f, indent=2)

    # Generate Markdown Table
    md = "# Graph Search Scaling Benchmark Results\n\n"
    md += "| Max Items | Naive Paths | Naive Time (s) | Graph Paths | Graph Time (s) | Pruned Paths | Pruning Time (s) | Path Reduction % |\n"
    md += "| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |\n"
    for r in results:
        reduction = 100.0 * (1.0 - (r['pruned_count'] / max(1, r['naive_count'])))
        md += f"| {r['max_items']} | {r['naive_count']} | {r['naive_time']:.4f} | {r['graph_count']} | {r['graph_time']:.4f} | {r['pruned_count']} | {r['pruning_time']:.4f} | {reduction:.2f}% |\n"

    with open("results/graph_scaling_benchmark.md", "w") as f:
        f.write(md)

    print("\nResults saved to results/graph_scaling_benchmark.md")

if __name__ == "__main__":
    run_scaling_benchmark()
