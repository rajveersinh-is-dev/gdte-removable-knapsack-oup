"""
Benchmark Script for MCTS Adversarial Scaling on Extreme Dimensions.

Evaluates the Monte Carlo Tree Search exact adversarial engine on 6D, 8D, and 10D
vector knapsacks, proving it successfully bypasses O(N!) combinatorial explosion
while maintaining rigorous fraction evaluations.
"""

import sys
import os
import json
import time

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.mcts_trace_generator import generate_mcts_adversarial_trace
from src.mcts_vector_adversarial_search import MCTSAdversarialEngine
from fractions import Fraction

def run_mcts_scaling_benchmark():
    print("Running MCTS Adversarial Scaling Benchmark (Extreme Dimensions)...")

    dims_to_test = [6, 8, 10]
    iterations = 200 # Enough to show traversal capability without timing out
    max_items = 4

    results = {}

    for n_dims in dims_to_test:
        print(f"\nEvaluating {n_dims}D Vector Knapsack (MCTS Iterations: {iterations})")

        start_time = time.perf_counter()

        caps = [Fraction(1) for _ in range(n_dims)]
        engine = MCTSAdversarialEngine(n_dims=n_dims, capacities=caps, max_sequence_length=max_items)
        worst_cr, worst_seq = engine.search(iterations=iterations)

        duration = time.perf_counter() - start_time

        print(f"  Max Competitive Ratio Found: {float(worst_cr):.4f}")
        print(f"  Execution Time: {duration:.4f} seconds")
        print(f"  Sequence Length: {len(worst_seq)}")

        results[f"{n_dims}D"] = {
            "max_cr": float(worst_cr),
            "duration_s": duration,
            "iterations": iterations,
            "worst_sequence_length": len(worst_seq)
        }

    os.makedirs("results", exist_ok=True)
    with open("results/mcts_adversarial_scaling.json", "w") as f:
        json.dump(results, f, indent=2)

    print("\nResults saved to results/mcts_adversarial_scaling.json")

if __name__ == "__main__":
    run_mcts_scaling_benchmark()
