"""
Benchmark script to establish empirical adversarial lower bounds for Vector GDTE.
"""
import sys
import os
import json
import time

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.advanced_adversarial_search import AdvancedAdversarialSearch

def run_bounds_discovery():
    print("Running Advanced Adversarial Search for empirical lower bounds...")
    results = {}

    # 1D bounds
    print("Testing 1D capacity...")
    search_1d = AdvancedAdversarialSearch(population_size=30, n_items=15, max_generations=15, n_dims=1)
    best_cr_1d, _ = search_1d.run()
    results["1D"] = float(best_cr_1d)
    print(f"Max Adversarial CR (1D): {best_cr_1d:.4f}")

    # 2D bounds
    print("Testing 2D capacity...")
    search_2d = AdvancedAdversarialSearch(population_size=30, n_items=15, max_generations=15, n_dims=2)
    best_cr_2d, _ = search_2d.run()
    results["2D"] = float(best_cr_2d)
    print(f"Max Adversarial CR (2D): {best_cr_2d:.4f}")

    os.makedirs("results", exist_ok=True)
    with open("results/adversarial_bounds.json", "w") as f:
        json.dump(results, f, indent=2)
    print("Saved bounds to results/adversarial_bounds.json")

if __name__ == "__main__":
    t0 = time.time()
    run_bounds_discovery()
    print(f"Discovery completed in {time.time() - t0:.2f} seconds.")
