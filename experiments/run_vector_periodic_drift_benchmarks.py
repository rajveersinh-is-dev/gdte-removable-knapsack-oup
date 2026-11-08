"""
Benchmark suite comparing Static Vector GDTE against Dynamic Vector Shadow Ensemble GDTE
under severe, periodic (e.g. sinusoidal/saw-tooth) concept drift schedules.
"""

import sys
import os
import json
import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.vector_gdte import VectorGuardedDualThresholdEviction
from src.vector_dynamic_gdte import VectorShadowEnsembleGDTE
from src.vector_nonstationary_trace_generator import generate_vector_periodic_drift_trace
from src.vector_models import solve_fractional_vector_knapsack_opt

def run_vector_periodic_drift_benchmarks():
    print("Running Vector Periodic Concept Drift Benchmarks...")

    n_replicates = 50
    capacities = np.array([1.0, 1.0])
    gamma = 0.0

    static_crs = []
    dynamic_crs = []

    for seed in range(n_replicates):
        trace = generate_vector_periodic_drift_trace(
            n_items=200,
            base_density=10.0,
            drift_amplitude=9.0,
            period=50,
            drift_type="sinusoidal",
            n_dims=2,
            weight_range=(0.02, 0.1),
            seed=seed
        )

        opt_val, true_duals, _ = solve_fractional_vector_knapsack_opt(trace, capacities)
        if opt_val == 0:
            continue

        # Static GDTE fixed to an initial naive prediction
        static_gdte = VectorGuardedDualThresholdEviction(
            capacities=capacities,
            predicted_dual_prices=np.array([2.0, 2.0]),
            gamma=gamma
        )
        st_state = static_gdte.process_sequence(trace)
        static_cr = opt_val / max(1e-9, st_state.net_value)
        static_crs.append(static_cr)

        # Dynamic GDTE
        dynamic_gdte = VectorShadowEnsembleGDTE(
            capacities=capacities,
            dual_price_candidates=[
                np.array([2.0, 2.0]),
                np.array([5.0, 5.0]),
                np.array([10.0, 10.0]),
                np.array([15.0, 15.0]),
                np.array([25.0, 25.0])
            ],
            gamma=gamma
        )
        dy_state = dynamic_gdte.process_sequence(trace)
        dynamic_cr = opt_val / max(1e-9, dy_state.net_value)
        dynamic_crs.append(dynamic_cr)

    res = {
        "static_mean_cr": float(np.mean(static_crs)),
        "static_std_cr": float(np.std(static_crs)),
        "dynamic_mean_cr": float(np.mean(dynamic_crs)),
        "dynamic_std_cr": float(np.std(dynamic_crs)),
    }

    print(f"Static Vector GDTE Mean CR:  {res['static_mean_cr']:.3f} ± {res['static_std_cr']:.3f}")
    print(f"Dynamic Vector GDTE Mean CR: {res['dynamic_mean_cr']:.3f} ± {res['dynamic_std_cr']:.3f}")

    os.makedirs("results", exist_ok=True)
    with open("results/vector_periodic_drift_benchmark.json", "w") as f:
        json.dump(res, f, indent=4)

    return res

if __name__ == "__main__":
    run_vector_periodic_drift_benchmarks()
