"""
Generates publication-quality figures for multidimensional Vector GDTE benchmarks.
"""
import os
import json
import numpy as np
import matplotlib.pyplot as plt

plt.rcParams.update({
    "font.family": "serif",
    "font.size": 11,
    "axes.labelsize": 12,
    "axes.titlesize": 13,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "legend.fontsize": 10,
    "figure.titlesize": 14,
    "lines.linewidth": 2.0,
    "lines.markersize": 6,
    "grid.alpha": 0.4,
    "grid.linestyle": "--",
    "figure.autolayout": True
})

def plot_vector_workload_comparison(benchmark_data):
    """Figure for multi-dimensional workload comparison."""
    workload_summary = benchmark_data.get("workloads", {})
    if not workload_summary:
        return

    distributions = ["Uniform", "Pareto", "Bimodal", "Proportional"]
    labels = ["Uniform", "Pareto", "Bimodal", "Proportional"]

    gdte = [workload_summary[d]["gdte_mean_cr"] for d in distributions]
    greedy = [workload_summary[d]["greedy_mean_cr"] for d in distributions]
    st = [workload_summary[d]["st_mean_cr"] for d in distributions]

    x = np.arange(len(labels))
    width = 0.25

    fig, ax = plt.subplots(figsize=(7.5, 4.8))
    ax.bar(x - width, gdte, width, label=r"Vector GDTE", color="#1b7837")
    ax.bar(x, st, width, label="Vector Static Threshold", color="#4575b4")
    ax.bar(x + width, greedy, width, label="Vector Greedy", color="#d73027")

    ax.set_ylabel("Mean Competitive Ratio (CR)")
    ax.set_title("2D Vector Knapsack Performance Across Workloads")
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.axhline(1.0, color="gray", linestyle=":", linewidth=1.0)
    ax.grid(True, axis="y")
    ax.legend(loc="upper left")

    plt.savefig("figures/vector_fig1_workload_comparison.png", dpi=300)
    plt.close()

def plot_vector_error_degradation(benchmark_data):
    """Figure for multi-dimensional error degradation."""
    error_curve = benchmark_data.get("error_curve", [])
    if not error_curve:
        return

    etas = [p["mean_eta"] for p in error_curve]
    crs = [p["mean_cr"] for p in error_curve]

    fig, ax = plt.subplots(figsize=(6.5, 4.5))
    ax.plot(etas, crs, color="#d95f02", marker='o', linestyle='-', label="Vector GDTE Observed Empirical CR")

    ax.set_xlabel(r"Normalized Relative Prediction Error $\eta$")
    ax.set_ylabel("Competitive Ratio (CR)")
    ax.set_title(r"Vector GDTE Error Degradation under Noisy Dual Prices")
    ax.grid(True)
    ax.legend(loc="upper left")

    plt.savefig("figures/vector_fig2_error_degradation.png", dpi=300)
    plt.close()


def main():
    os.makedirs("figures", exist_ok=True)
    try:
        with open("results/vector_benchmark_summary.json", "r") as f:
            data = json.load(f)

        plot_vector_workload_comparison(data)
        plot_vector_error_degradation(data)
        print("[SUCCESS] Vector plots generated successfully in figures/")
    except FileNotFoundError:
        print("Vector benchmark data not found. Run run_vector_benchmarks.py first.")

if __name__ == "__main__":
    main()
