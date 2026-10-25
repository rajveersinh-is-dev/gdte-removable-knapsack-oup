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
import math
from src.vector_trace_generator import (
    generate_vector_uniform_trace,
    generate_vector_bimodal_trace,
    generate_vector_pareto_trace,
    generate_vector_proportional_trace
)

def run_single_vector_benchmark(
    trace: List[VectorItem],
    caps: np.ndarray,
    gamma: float = 0.0,
    pred_duals: np.ndarray = None
) -> Dict[str, float]:
    opt_val, true_duals, _ = solve_fractional_vector_knapsack_opt(trace, caps)

    if pred_duals is None:
        pred_duals = true_duals

    # GDTE
    gdte = VectorGuardedDualThresholdEviction(caps, pred_duals, gamma=gamma)
    st_gdte = gdte.process_sequence(trace)
    cr_gdte = opt_val / max(1e-9, st_gdte.net_value)

    # Greedy
    greedy = VectorGreedyNoEviction(caps)
    st_greedy = greedy.process_sequence(trace)
    cr_greedy = opt_val / max(1e-9, st_greedy.net_value)

    # Static Threshold
    st_algo = VectorStaticThreshold(caps, true_duals, threshold=1.0)
    st_st = st_algo.process_sequence(trace)
    cr_st = opt_val / max(1e-9, st_st.net_value)

    return {
        "opt_val": float(opt_val),
        "gdte_cr": float(cr_gdte),
        "greedy_cr": float(cr_greedy),
        "st_cr": float(cr_st)
    }

def measure_vector_latency(trace_size: int = 1000, n_dims: int = 2) -> Dict[str, float]:
    """Measures per-item servicing latency in-process for vector knapsack."""
    trace = generate_vector_uniform_trace(n_items=trace_size, n_dims=n_dims, seed=42)
    caps = np.ones(n_dims)
    _, duals, _ = solve_fractional_vector_knapsack_opt(trace, caps)

    # Warmup
    for _ in range(5):
        gdte = VectorGuardedDualThresholdEviction(caps, duals)
        _ = gdte.process_sequence(trace)

    latencies_us = []
    n_runs = 30
    for _ in range(n_runs):
        gdte = VectorGuardedDualThresholdEviction(caps, duals)
        t0 = time.perf_counter_ns()
        _ = gdte.process_sequence(trace)
        t1 = time.perf_counter_ns()
        latencies_us.append(((t1 - t0) / 1000.0) / trace_size)

    return {
        "mean_latency_us": float(np.mean(latencies_us)),
        "std_latency_us": float(np.std(latencies_us)),
        "p95_latency_us": float(np.percentile(latencies_us, 95))
    }


def run_vector_suite():
    print("Running Vector Knapsack Benchmarks...")
    caps = np.array([1.0, 1.0]) # 2D benchmark

    workloads = {
        "Uniform": generate_vector_uniform_trace,
        "Bimodal": generate_vector_bimodal_trace,
        "Pareto": generate_vector_pareto_trace,
        "Proportional": generate_vector_proportional_trace
    }

    workload_summary = {}

    print("\n=== 1. Workload Distributions ===")
    for name, generator in workloads.items():
        crs_gdte = []
        crs_greedy = []
        crs_st = []
        for seed in range(400, 450):
            trace = generator(n_items=50, n_dims=2, seed=seed)
            res = run_single_vector_benchmark(trace, caps, gamma=0.0)
            crs_gdte.append(res["gdte_cr"])
            crs_greedy.append(res["greedy_cr"])
            crs_st.append(res["st_cr"])

        workload_summary[name] = {
            "gdte_mean_cr": float(np.mean(crs_gdte)),
            "greedy_mean_cr": float(np.mean(crs_greedy)),
            "st_mean_cr": float(np.mean(crs_st))
        }
        print(f"{name} 2D - GDTE CR: {workload_summary[name]['gdte_mean_cr']:.3f}, Greedy CR: {workload_summary[name]['greedy_mean_cr']:.3f}, ST CR: {workload_summary[name]['st_mean_cr']:.3f}")

    print("\n=== 2. Error Degradation (eta) ===")
    error_scalings = [0.1, 0.5, 1.0, 2.0, 5.0, 10.0]
    error_curve = []

    for s in error_scalings:
        rep_crs = []
        rep_eta = []
        for seed in range(30):
            trace = generate_vector_uniform_trace(n_items=50, n_dims=2, seed=seed)
            opt_frac, true_duals, _ = solve_fractional_vector_knapsack_opt(trace, caps)
            pred_duals = true_duals * s

            # Simple vector eta approximation
            norm_true = np.linalg.norm(true_duals)
            norm_pred = np.linalg.norm(pred_duals)
            eta = abs(norm_true - norm_pred) / max(1e-9, norm_true, norm_pred)

            res = run_single_vector_benchmark(trace, caps, gamma=0.0, pred_duals=pred_duals)
            rep_crs.append(res["gdte_cr"])
            rep_eta.append(eta)

        error_curve.append({
            "scaling": s,
            "mean_eta": float(np.mean(rep_eta)),
            "mean_cr": float(np.mean(rep_crs))
        })

    print("\n=== 3. Revocation Penalty Frontier (gamma) ===")
    gammas = [0.0, 0.1, 0.3, 0.5, 0.8]
    penalty_curve = []

    for g in gammas:
        theoretical_mu = (1.0 + math.sqrt(5.0 + 4.0 * g)) / 2.0
        rep_crs = []
        for seed in range(30):
            trace = generate_vector_uniform_trace(n_items=50, n_dims=2, seed=seed)
            opt_frac, true_duals, _ = solve_fractional_vector_knapsack_opt(trace, caps)

            # Stress test with 3x overestimate
            res = run_single_vector_benchmark(trace, caps, gamma=g, pred_duals=true_duals * 3.0)
            rep_crs.append(res["gdte_cr"])

        penalty_curve.append({
            "gamma": g,
            "theoretical_mu": theoretical_mu,
            "observed_mean_cr": float(np.mean(rep_crs)),
            "observed_max_cr": float(np.max(rep_crs))
        })

    print("\n=== 4. Vector Latency Profiling ===")
    latency_results = measure_vector_latency(1000, 2)
    print(f"Mean Per-Item Vector Latency: {latency_results['mean_latency_us']:.3f} us (p95: {latency_results['p95_latency_us']:.3f} us)")

    payload = {
        "workloads": workload_summary,
        "error_curve": error_curve,
        "penalty_curve": penalty_curve,
        "latency": latency_results
    }

    os.makedirs("results", exist_ok=True)
    with open("results/vector_benchmark_summary.json", "w") as f:
        json.dump(payload, f, indent=2)

    # Generate Markdown Table
    table_md = "# Vector Knapsack Benchmark Summary\n\n"
    table_md += "### 1. Workload Distributions\n\n"
    table_md += "| Workload | GDTE Mean CR | Greedy CR | Static Threshold CR |\n"
    table_md += "| :--- | :---: | :---: | :---: |\n"
    for name, stats in workload_summary.items():
        table_md += f"| {name} | **{stats['gdte_mean_cr']:.3f}** | {stats['greedy_mean_cr']:.3f} | {stats['st_mean_cr']:.3f} |\n"

    table_md += "\n### 2. Error Degradation\n\n"
    table_md += "| Prediction Scaling | Approx $\\eta$ | GDTE Mean CR |\n"
    table_md += "| :---: | :---: | :---: |\n"
    for ec in error_curve:
        table_md += f"| {ec['scaling']}x | {ec['mean_eta']:.3f} | {ec['mean_cr']:.3f} |\n"

    table_md += "\n### 3. Revocation Penalty\n\n"
    table_md += "| Penalty $\\gamma$ | Theoretical $\\mu(\\gamma)$ | Observed Max CR |\n"
    table_md += "| :---: | :---: | :---: |\n"
    for pc in penalty_curve:
        table_md += f"| {pc['gamma']:.2f} | {pc['theoretical_mu']:.3f} | {pc['observed_max_cr']:.3f} |\n"

    table_md += f"\n### 4. Latency\n- Mean: {latency_results['mean_latency_us']:.3f} $\\mu$s\n- p95: {latency_results['p95_latency_us']:.3f} $\\mu$s\n"

    with open("results/vector_benchmark_table.md", "w") as f:
        f.write(table_md)

if __name__ == "__main__":
    t0 = time.time()
    run_vector_suite()
    t1 = time.time()
    print(f"Benchmarks completed in {t1-t0:.2f} seconds.")
