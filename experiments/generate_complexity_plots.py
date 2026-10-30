"""
Generates log-log scaling charts from the complexity profiling JSON.
"""

import json
import os
import matplotlib.pyplot as plt

def generate_plots():
    json_path = "results/complexity_profiling.json"
    if not os.path.exists(json_path):
        print(f"Error: {json_path} not found. Run run_complexity_profiling.py first.")
        return

    with open(json_path, "r") as f:
        data = json.load(f)

    os.makedirs("figures", exist_ok=True)

    # 1. Plot Exact vs Float
    plt.figure(figsize=(8, 6))

    # We will plot the three series on a log-log scale
    # Since N values differ significantly, log-log makes it easy to visualize slopes (exponents)

    for key, label in [
        ("exact_scalar_bb", "Exact Scalar B&B"),
        ("exact_vector_bb", "Exact Vector B&B (2D)"),
        ("float_vector_gdte", "Float64 Vector GDTE")
    ]:
        if key in data:
            n_vals = data[key]["n_values"]
            t_vals = data[key]["times"]
            b = data[key]["b"]
            plt.plot(n_vals, t_vals, marker='o', label=f"{label} (O(N^{b:.2f}))")

    plt.xscale('log')
    plt.yscale('log')
    plt.xlabel('Number of Items (N)')
    plt.ylabel('Execution Time (seconds)')
    plt.title('Asymptotic Complexity: Exact vs Float Execution')
    plt.grid(True, which="both", ls="--", alpha=0.5)
    plt.legend()

    plt.tight_layout()
    plt.savefig("figures/fig_complexity_scaling.png", dpi=300)
    print("Saved complexity scaling plot to figures/fig_complexity_scaling.png")

if __name__ == "__main__":
    generate_plots()
