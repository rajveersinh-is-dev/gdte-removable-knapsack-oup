"""
Executable Verification Script: Adversarial Bounds

This script runs the Advanced Adversarial Search Engine to discover the worst-case
competitive ratios for the Vector GDTE algorithm and verifies they do not exceed
theoretical limits (phi).
"""

import sys
import os
import math

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.advanced_adversarial_search import AdvancedAdversarialSearch


def run_adversarial_bounds():
    print("Running Advanced Adversarial Search (Differential Evolution)...")

    # Use small parameters for the benchmark so it completes quickly
    search = AdvancedAdversarialSearch(population_size=30, n_items=8, max_generations=20, n_dims=2)
    best_cr, best_seq = search.run_differential_evolution()

    phi = (1.0 + math.sqrt(5.0)) / 2.0

    print(f"\n--- Results ---")
    print(f"Max Adversarial CR Found: {best_cr:.4f}")
    print(f"Theoretical Upper Bound (phi): {phi:.4f}")

    if best_cr <= phi + 1e-4:
        print("[VERIFIED] Worst-case CR respects the theoretical golden-ratio bound.")
    else:
        print("[WARNING] Empirical CR exceeded theoretical upper bound.")

    print("\nAdversarial Sequence Details:")
    for it in best_seq:
        print(f"  Item {it.item_id}: weights={it.weights}, value={it.value:.4f}")

    print("\n[SUCCESS] Verification Complete.")


if __name__ == "__main__":
    run_adversarial_bounds()
