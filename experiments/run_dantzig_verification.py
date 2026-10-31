"""
Multi-Dimensional Dantzig Verifier Experiment Script.

Generates random and structured multi-dimensional knapsack instances,
computes the continuous independent Multi-Dimensional Dantzig upper bound,
and verifies it rigorously against the exact fractional LP solution.
"""

import numpy as np
import time
from src.vector_models import VectorItem
from src.vector_dantzig_verifier import verify_dantzig_bounds

def run_dantzig_verification():
    print("==========================================================")
    print(" Multi-Dimensional Dantzig Bound Non-Exact Verification")
    print("==========================================================")

    np.random.seed(42)
    n_instances = 50
    dims_list = [2, 3, 5]
    items_range = [10, 50, 100]

    all_valid = True
    total_gap = 0.0
    count = 0

    print(f"{'Dims':<6} | {'Items':<6} | {'Dantzig Bound':<15} | {'LP Opt':<15} | {'Gap (Bound - LP)':<18} | {'Valid'}")
    print("-" * 75)

    for dims in dims_list:
        for n_items in items_range:
            for _ in range(3): # Run 3 random instances for each config
                # Generate random capacities
                capacities = np.random.uniform(5.0, 20.0, size=dims)

                # Generate items
                items = []
                for i in range(n_items):
                    weights = np.random.uniform(0.1, 5.0, size=dims)
                    value = np.random.uniform(1.0, 10.0)
                    items.append(VectorItem(i, weights, value))

                start_time = time.perf_counter()
                result = verify_dantzig_bounds(items, capacities)
                end_time = time.perf_counter()

                dantzig_bound = result["dantzig_bound"]
                lp_opt = result["lp_opt"]
                gap = result["gap"]
                is_valid = result["is_valid"]

                print(f"{dims:<6} | {n_items:<6} | {dantzig_bound:<15.4f} | {lp_opt:<15.4f} | {gap:<18.4f} | {'YES' if is_valid == 1.0 else 'NO'}")

                if is_valid == 0.0:
                    all_valid = False

                total_gap += gap
                count += 1

    print("-" * 75)
    print(f"Total Instances Verified : {count}")
    print(f"Average Bound Gap        : {total_gap / count:.4f}")
    print(f"Strict Upper Bound Valid : {'PASSED (100%)' if all_valid else 'FAILED'}")
    print("==========================================================\n")

    if not all_valid:
        raise RuntimeError("Multi-Dimensional Dantzig bounds failed verification! LP optimum exceeded the bound.")

if __name__ == "__main__":
    run_dantzig_verification()
