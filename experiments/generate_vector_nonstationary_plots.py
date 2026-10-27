"""
Generates plots for Vector Non-Stationary Shift Benchmarks.
"""

import os
import json
import matplotlib.pyplot as plt

plt.rcParams.update({
    "font.family": "serif",
    "font.size": 11,
    "axes.labelsize": 12,
    "axes.titlesize": 13,
})

def plot_vector_nonstationary_results():
    if not os.path.exists("results/vector_nonstationary_benchmark.json"):
        print("Run run_vector_nonstationary_benchmarks.py first.")
        return

    with open("results/vector_nonstationary_benchmark.json", "r") as f:
        data = json.load(f)

    labels = ['Static Vector GDTE\n(Miscalibrated)', 'Shadow Ensemble\nDynamic Vector GDTE']
    means = [data["static_mean_cr"], data["dynamic_mean_cr"]]
    stds = [data["static_std_cr"], data["dynamic_std_cr"]]

    fig, ax = plt.subplots(figsize=(6, 5))
    ax.bar(labels, means, yerr=stds, capsize=10, color=['#d73027', '#1b7837'], alpha=0.8)

    ax.set_ylabel("Mean Competitive Ratio (CR)")
    ax.set_title("Vector Knapsack Performance under Distribution Shifts")
    ax.set_ylim(0.9, max(means) + max(stds) + 0.5)
    ax.axhline(1.0, color="gray", linestyle=":", linewidth=1.5)
    ax.grid(True, axis="y", alpha=0.3)

    # Add text labels on bars
    for i, v in enumerate(means):
        ax.text(i, v + 0.05, f"{v:.3f}", ha='center', fontweight='bold')

    os.makedirs("figures", exist_ok=True)
    plt.savefig("figures/fig7_vector_nonstationary_adaptation.png", dpi=300)
    plt.close()
    print("Saved figures/fig7_vector_nonstationary_adaptation.png")

if __name__ == "__main__":
    plot_vector_nonstationary_results()
