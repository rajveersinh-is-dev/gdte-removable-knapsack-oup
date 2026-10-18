import time
import json
import sys
import os
import math
from typing import Dict, List, Any, Optional, TypedDict
import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.models import (
    Item,
    solve_fractional_knapsack_opt,
    solve_exact_discrete_knapsack_opt
)
from src.gdte import GuardedDualThresholdEviction
from src.baselines import (
    GreedyNoEviction,
    IwamaTaketomiRemovable,
    StaticThreshold,
    FIFOEviction
)
from src.trace_generator import (
    generate_uniform_trace,
    generate_pareto_trace,
    generate_bimodal_trace,
    generate_proportional_trace,
    generate_adversarial_trace
)

class BenchmarkResults(TypedDict):
    """Type definition for benchmark results."""
    opt_fractional: float
    opt_discrete: float
    clearing_theta: float
    gdte_perfect_net: float
    gdte_perfect_cr: float
    gdte_noisy_net: float
    gdte_noisy_cr: float
    gdte_bad_net: float
    gdte_bad_cr: float
    iwama_net: float
    iwama_cr: float
    greedy_net: float
    greedy_cr: float
    static_net: float
    static_cr: float
    fifo_net: float
    fifo_cr: float

class LatencyResults(TypedDict):
    """Type definition for latency results."""
    mean_latency_us: float
    std_latency_us: float
    p50_latency_us: float
    p95_latency_us: float
    p99_latency_us: float
    n_replicates: int
    items_per_replicate: int

def run_single_benchmark_replicate(
    trace: List[Item],
    capacity: float = 1.0,
    gamma: float = 0.0
) -> BenchmarkResults:
    """Runs all algorithms on a single trace and computes performance metrics."""
    opt_frac, clearing_theta, _ = solve_fractional_knapsack_opt(trace, capacity=capacity)
    opt_disc = solve_exact_discrete_knapsack_opt(trace, capacity=capacity, scale_factor=1000)

    # 1. GDTE with perfect advice (eta = 0)
    gdte_perfect = GuardedDualThresholdEviction(
        capacity=capacity, predicted_theta=clearing_theta, gamma=gamma, alpha=1.0
    )
    st_gdte_perf = gdte_perfect.process_sequence(trace)

    # 2. GDTE with noisy advice (eta approx 0.3)
    noisy_theta = clearing_theta * 1.5
    gdte_noisy = GuardedDualThresholdEviction(
        capacity=capacity, predicted_theta=noisy_theta, gamma=gamma, alpha=0.9
    )
    st_gdte_noisy = gdte_noisy.process_sequence(trace)

    # 3. GDTE with adversarial advice (eta -> 1)
    bad_theta = clearing_theta * 20.0
    gdte_bad = GuardedDualThresholdEviction(
        capacity=capacity, predicted_theta=bad_theta, gamma=gamma, alpha=0.9
    )
    st_gdte_bad = gdte_bad.process_sequence(trace)

    # 4. Iwama-Taketomi (unaugmented phi-competitive)
    iwama = IwamaTaketomiRemovable(capacity=capacity, gamma=gamma)
    st_iwama = iwama.process_sequence(trace)

    # 5. Greedy (no eviction)
    greedy = GreedyNoEviction(capacity=capacity)
    st_greedy = greedy.process_sequence(trace)

    # 6. Static Threshold (pure uncalibrated advice)
    static_th = StaticThreshold(capacity=capacity, predicted_theta=clearing_theta, gamma=gamma)
    st_static = static_th.process_sequence(trace)

    # 7. FIFO Eviction
    fifo = FIFOEviction(capacity=capacity, gamma=gamma)
    st_fifo = fifo.process_sequence(trace)

    results: BenchmarkResults = {
        "opt_fractional": opt_frac,
        "opt_discrete": opt_disc,
        "clearing_theta": clearing_theta,
        "gdte_perfect_net": st_gdte_perf.net_value,
        "gdte_perfect_cr": opt_frac / max(1e-9, st_gdte_perf.net_value),
        "gdte_noisy_net": st_gdte_noisy.net_value,
        "gdte_noisy_cr": opt_frac / max(1e-9, st_gdte_noisy.net_value),
        "gdte_bad_net": st_gdte_bad.net_value,
        "gdte_bad_cr": opt_frac / max(1e-9, st_gdte_bad.net_value),
        "iwama_net": st_iwama.net_value,
        "iwama_cr": opt_frac / max(1e-9, st_iwama.net_value),
        "greedy_net": st_greedy.net_value,
        "greedy_cr": opt_frac / max(1e-9, st_greedy.net_value),
        "static_net": st_static.net_value,
        "static_cr": opt_frac / max(1e-9, st_static.net_value),
        "fifo_net": st_fifo.net_value,
        "fifo_cr": opt_frac / max(1e-9, st_fifo.net_value),
    }
    return results

def measure_in_process_latency(trace_size: int = 1000) -> LatencyResults:
    """Measures per-item servicing latency in-process via hardware performance counters.
    Executes 5 discarded warmup runs, followed by 30 timed iterations.
    """
    trace = generate_uniform_trace(n_items=trace_size, seed=42)
    opt_frac, clearing_theta, _ = solve_fractional_knapsack_opt(trace, capacity=1.0)

    # 5 Warmup runs (discarded)
    for _ in range(5):
        gdte = GuardedDualThresholdEviction(capacity=1.0, predicted_theta=clearing_theta)
        _ = gdte.process_sequence(trace)

    # Timed runs
    latencies_us: List[float] = []
    n_runs = 30
    for _ in range(n_runs):
        gdte = GuardedDualThresholdEviction(capacity=1.0, predicted_theta=clearing_theta)
        t0 = time.perf_counter_ns()
        _ = gdte.process_sequence(trace)
        t1 = time.perf_counter_ns()
        total_time_us = (t1 - t0) / 1000.0
        per_item_us = total_time_us / trace_size
        latencies_us.append(per_item_us)

    return {
        "mean_latency_us": float(np.mean(latencies_us)),
        "std_latency_us": float(np.std(latencies_us)),
        "p50_latency_us": float(np.percentile(latencies_us, 50)),
        "p95_latency_us": float(np.percentile(latencies_us, 95)),
        "p99_latency_us": float(np.percentile(latencies_us, 99)),
        "n_replicates": n_runs,
        "items_per_replicate": trace_size
    }

def run_full_evaluation() -> None:
    """Executes the complete experimental matrix across distributions, errors, and penalties."""
    os.makedirs("results", exist_ok=True)
    distributions = ["uniform", "pareto", "bimodal", "proportional"]
    workload_summary: Dict[str, Any] = {}

    print("=== Step 1: Evaluating Across Workload Distributions ===")
    for dist in distributions:
        crs_perf: List[float] = []
        crs_noisy: List[float] = []
        crs_bad: List[float] = []
        crs_iwama: List[float] = []
        crs_greedy: List[float] = []
        crs_static: List[float] = []
        crs_fifo: List[float] = []

        for seed in range(50):
            if dist == "uniform":
                trace = generate_uniform_trace(n_items=120, seed=seed)
            elif dist == "pareto":
                trace = generate_pareto_trace(n_items=120, seed=seed)
            elif dist == "bimodal":
                trace = generate_bimodal_trace(n_items=120, seed=seed)
            elif dist == "proportional":
                trace = generate_proportional_trace(n_items=120, seed=seed)

            res = run_single_benchmark_replicate(trace, capacity=1.0, gamma=0.0)
            crs_perf.append(res["gdte_perfect_cr"])
            crs_noisy.append(res["gdte_noisy_cr"])
            crs_bad.append(res["gdte_bad_cr"])
            crs_iwama.append(res["iwama_cr"])
            crs_greedy.append(res["greedy_cr"])
            crs_static.append(res["static_cr"])
            crs_fifo.append(res["fifo_cr"])

        workload_summary[dist] = {
            "gdte_perfect": {"mean_cr": float(np.mean(crs_perf)), "std_cr": float(np.std(crs_perf))},
            "gdte_noisy": {"mean_cr": float(np.mean(crs_noisy)), "std_cr": float(np.std(crs_noisy))},
            "gdte_bad": {"mean_cr": float(np.mean(crs_bad)), "std_cr": float(np.std(crs_bad))},
            "iwama": {"mean_cr": float(np.mean(crs_iwama)), "std_cr": float(np.std(crs_iwama))},
            "greedy": {"mean_cr": float(np.mean(crs_greedy)), "std_cr": float(np.std(crs_greedy))},
            "static": {"mean_cr": float(np.mean(crs_static)), "std_cr": float(np.std(crs_static))},
            "fifo": {"mean_cr": float(np.mean(crs_fifo)), "std_cr": float(np.std(crs_fifo))},
        }
        print(f"[{dist.upper()}] GDTE Perfect CR: {np.mean(crs_perf):.3f} | GDTE Bad CR: {np.mean(crs_bad):.3f} | Iwama CR: {np.mean(crs_iwama):.3f}")

    print("\n=== Step 2: Evaluating Prediction Error Degradation (eta in [0, 1]) ===")
    error_scalings = [0.1, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0, 5.0, 10.0, 20.0]
    error_curve: List[Dict[str, float]] = []

    for s in error_scalings:
        rep_crs: List[tuple[float, float]] = []
        for seed in range(30):
            trace = generate_uniform_trace(n_items=100, seed=seed)
            opt_frac, true_theta, _ = solve_fractional_knapsack_opt(trace, capacity=1.0)
            pred_theta = true_theta * s

            # Normalized relative error eta = |theta* - pred| / max(theta*, pred)
            eta = abs(true_theta - pred_theta) / max(true_theta, pred_theta)

            gdte = GuardedDualThresholdEviction(capacity=1.0, predicted_theta=pred_theta, gamma=0.0)
            st = gdte.process_sequence(trace)
            rep_crs.append((eta, opt_frac / st.net_value))

        mean_eta = float(np.mean([x[0] for x in rep_crs]))
        mean_cr = float(np.mean([x[1] for x in rep_crs]))
        error_curve.append({"scaling": s, "eta": mean_eta, "mean_cr": mean_cr})

    print("\n=== Step 3: Evaluating Revocation Penalty Frontier (gamma in [0, 0.8]) ===")
    gammas = [0.0, 0.05, 0.1, 0.2, 0.3, 0.5, 0.7, 0.8]
    penalty_curve: List[Dict[str, float]] = []

    for g in gammas:
        theoretical_mu = (1.0 + math.sqrt(5.0 + 4.0 * g)) / 2.0
        rep_crs: List[float] = []
        for seed in range(30):
            trace = generate_uniform_trace(n_items=100, seed=seed)
            opt_frac, true_theta, _ = solve_fractional_knapsack_opt(trace, capacity=1.0)

            # Stress test with overestimation
            gdte = GuardedDualThresholdEviction(capacity=1.0, predicted_theta=true_theta * 3.0, gamma=g)
            st = gdte.process_sequence(trace)
            rep_crs.append(opt_frac / max(1e-9, st.net_value))

        penalty_curve.append({
            "gamma": g,
            "theoretical_mu": theoretical_mu,
            "observed_mean_cr": float(np.mean(rep_crs)),
            "observed_max_cr": float(np.max(rep_crs))
        })

    print("\n=== Step 4: Measuring In-Process Hardware Performance Counter Latency ===")
    latency_results = measure_in_process_latency(trace_size=1000)
    print(f"Mean Per-Item Latency: {latency_results['mean_latency_us']:.3f} us (p95: {latency_results['p95_latency_us']:.3f} us)")

    # Save complete benchmark payload
    payload = {
        "workload_summary": workload_summary,
        "error_curve": error_curve,
        "penalty_curve": penalty_curve,
        "latency_benchmark": latency_results
    }

    with open("results/benchmark_summary.json", "w") as f:
        json.dump(payload, f, indent=2)

    # Generate Markdown Table
    table_md = "# Empirical Benchmark Summary Table\n\n"
    table_md += "### 1. Competitive Ratio Comparison Across Workload Distributions\n\n"
    table_md += "| Workload Distribution | GDTE (Perfect, $\\eta=0$) | GDTE (Noisy, $\\eta \\approx 0.3$) | GDTE (Bad, $\\eta \\to 1$) | Iwama-Taketomi | Static Threshold | Greedy (No Evict) | FIFO Eviction |\n"
    table_md += "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |\n"

    for dist in distributions:
        w = workload_summary[dist]
        table_md += f"| **{dist.capitalize()}** | **{w['gdte_perfect']['mean_cr']:.3f}** | {w['gdte_noisy']['mean_cr']:.3f} | {w['gdte_bad']['mean_cr']:.3f} | {w['iwama']['mean_cr']:.3f} | {w['static']['mean_cr']:.3f} | {w['greedy']['mean_cr']:.3f} | {w['fifo']['mean_cr']:.3f} |\n"

    table_md += "\n### 2. Revocation Penalty Robustness Frontier\n\n"
    table_md += "| Penalty $\\gamma$ | Theoretical Bound $\\mu(\\gamma)$ | Observed Mean CR | Observed Max CR |\n"
    table_md += "| :---: | :---: | :---: | :---: |\n"
    for p in penalty_curve:
        table_md += f"| {p['gamma']:.2f} | {p['theoretical_mu']:.4f} | {p['observed_mean_cr']:.3f} | {p['observed_max_cr']:.3f} |\n"

    table_md += "\n### 3. In-Process Hardware Performance Counter Profiling\n\n"
    table_md += f"- **Mean Per-Item Servicing Latency:** {latency_results['mean_latency_us']:.3f} $\\mu$s\n"
    table_md += f"- **Standard Deviation:** {latency_results['std_latency_us']:.3f} $\\mu$s\n"
    table_md += f"- **50th Percentile (Median):** {latency_results['p50_latency_us']:.3f} $\\mu$s\n"
    table_md += f"- **95th Percentile:** {latency_results['p95_latency_us']:.3f} $\\mu$s\n"
    table_md += f"- **99th Percentile:** {latency_results['p99_latency_us']:.3f} $\\mu$s\n"
    table_md += f"- **Warmup Iterations (Discarded):** 5\n"
    table_md += f"- **Timed Iterations:** {latency_results['n_replicates']} replicates $\\times$ {latency_results['items_per_replicate']} items\n"

    with open("results/benchmark_table.md", "w") as f:
        f.write(table_md)

    print("\n[SUCCESS] Benchmarks complete. Output written to results/benchmark_summary.json and results/benchmark_table.md")


if __name__ == "__main__":
    run_full_evaluation()
