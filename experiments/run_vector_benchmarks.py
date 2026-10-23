"""
Empirical benchmark suite for multidimensional vector knapsack.
"""

import time
import json
import sys
import os
import numpy as np
from typing import List, Dict

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.vector_models import VectorItem, solve_fractional_vector_knapsack_opt
from src.vector_gdte import VectorGuardedDualThresholdEviction
from src.vector_baselines import VectorGreedyNoEviction, VectorStaticThreshold
from src.vector_trace_generator import generate_vector_uniform_trace, generate_vector_bimodal_trace

def run_single_vector_benchmark(trace: List[VectorItem], caps: np.ndarray, gamma: float = 0.0) -> Dict[str, float]:
    opt_val, duals, _ = solve_fractional_vector_knapsack_opt(trace, caps)

    # GDTE
    gdte = VectorGuardedDualThresholdEviction(caps, duals, gamma=gamma)
    st_gdte = gdte.process_sequence(trace)
    cr_gdte = opt_val / max(1e-9, st_gdte.net_value)

    # Greedy
    greedy = VectorGreedyNoEviction(caps)
    st_greedy = greedy.process_sequence(trace)
    cr_greedy = opt_val / max(1e-9, st_greedy.net_value)

    # Static Threshold
    st_algo = VectorStaticThreshold(caps, duals, threshold=1.0)
    st_st = st_algo.process_sequence(trace)
    cr_st = opt_val / max(1e-9, st_st.net_value)

    return {
        "opt_val": float(opt_val),
        "gdte_cr": float(cr_gdte),
        "greedy_cr": float(cr_greedy),
        "st_cr": float(cr_st)
    }

def run_vector_suite():
    print("Running Vector Knapsack Benchmarks...")
    caps = np.array([1.0, 1.0]) # 2D benchmark
    results = []

    # Uniform Workload
    crs_gdte = []
    crs_greedy = []
    crs_st = []
    for seed in range(400, 450):
        trace = generate_vector_uniform_trace(n_items=50, n_dims=2, seed=seed)
        res = run_single_vector_benchmark(trace, caps, gamma=0.0)
        crs_gdte.append(res["gdte_cr"])
        crs_greedy.append(res["greedy_cr"])
        crs_st.append(res["st_cr"])

    res_uniform = {
        "workload": "Uniform 2D",
        "gdte_mean_cr": float(np.mean(crs_gdte)),
        "greedy_mean_cr": float(np.mean(crs_greedy)),
        "st_mean_cr": float(np.mean(crs_st))
    }
    print(f"Uniform 2D - GDTE CR: {res_uniform['gdte_mean_cr']:.3f}, Greedy CR: {res_uniform['greedy_mean_cr']:.3f}, ST CR: {res_uniform['st_mean_cr']:.3f}")
    results.append(res_uniform)

    # Bimodal Workload
    crs_gdte = []
    crs_greedy = []
    crs_st = []
    for seed in range(500, 550):
        trace = generate_vector_bimodal_trace(n_items=50, n_dims=2, seed=seed)
        res = run_single_vector_benchmark(trace, caps, gamma=0.0)
        crs_gdte.append(res["gdte_cr"])
        crs_greedy.append(res["greedy_cr"])
        crs_st.append(res["st_cr"])

    res_bimodal = {
        "workload": "Bimodal 2D",
        "gdte_mean_cr": float(np.mean(crs_gdte)),
        "greedy_mean_cr": float(np.mean(crs_greedy)),
        "st_mean_cr": float(np.mean(crs_st))
    }
    print(f"Bimodal 2D - GDTE CR: {res_bimodal['gdte_mean_cr']:.3f}, Greedy CR: {res_bimodal['greedy_mean_cr']:.3f}, ST CR: {res_bimodal['st_mean_cr']:.3f}")
    results.append(res_bimodal)

    os.makedirs("results", exist_ok=True)
    with open("results/vector_benchmark_summary.json", "w") as f:
        json.dump(results, f, indent=2)

if __name__ == "__main__":
    t0 = time.time()
    run_vector_suite()
    t1 = time.time()
    print(f"Benchmarks completed in {t1-t0:.2f} seconds.")
