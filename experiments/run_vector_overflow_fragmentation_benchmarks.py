"""
Benchmark Script for Vector Capacity Overflow Fragmentation.

Maps multi-dimensional traces against empirical float64 solvers vs rational solvers
to prove the necessity of exact fractions when operating near capacity boundaries.
"""

import os
import sys
import json
from fractions import Fraction

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.vector_float_overflow_tracker import VectorFloatOverflowTracker
from src.vector_exact_models import ExactVectorItem
from src.vector_stress_generators import generate_epsilon_overflow_trace

def run_overflow_fragmentation_benchmarks():
    print("Running Vector Overflow Fragmentation Benchmarks...")

    dims_to_test = [2, 3, 5]
    results = {}

    for n_dims in dims_to_test:
        print(f"\nEvaluating Overflow Tracking for {n_dims}D...")

        tracker = VectorFloatOverflowTracker(n_dims=n_dims, float_tolerance=0.0) # Zero tolerance to expose pure IEEE-754 gaps

        capacities = [Fraction(1) for _ in range(n_dims)]

        # We generate a trace designed to cause IEEE 754 float64 overflow
        # The stress generator should provide items that exactly sum to 1 but float sum > 1

        # We must convert float trace items into ExactVectorItems for the tracker
        float_trace = generate_epsilon_overflow_trace(n_dims=n_dims, seed=42)
        exact_trace = []
        for it in float_trace:
            # We convert float back to exact representation directly
            exact_weights = tuple(Fraction(w) for w in it.weights)
            exact_trace.append(ExactVectorItem(it.item_id, exact_weights, Fraction(it.value)))

        metrics = tracker.track_fragmentation(exact_trace, capacities)

        print(f"  Gap Items Count: {metrics['gap_items_count']}")
        print(f"  Value Loss Fraction: {metrics['value_loss_fraction']}")
        print(f"  Divergence Index: {metrics['divergence_index']}")

        results[f"{n_dims}D"] = {
            "gap_items_count": metrics["gap_items_count"],
            "value_loss_fraction": str(metrics["value_loss_fraction"]),
            "value_loss_float": float(metrics["value_loss_fraction"]),
            "divergence_index": metrics["divergence_index"]
        }

    os.makedirs("results", exist_ok=True)

    with open("results/vector_overflow_fragmentation.json", "w") as f:
        json.dump(results, f, indent=2)

    print("\nResults saved to results/vector_overflow_fragmentation.json")

if __name__ == "__main__":
    run_overflow_fragmentation_benchmarks()
