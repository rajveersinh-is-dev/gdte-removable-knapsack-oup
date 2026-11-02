"""
Experiment script generating stress trace visualizations.
"""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.vector_stress_generators import generate_hyperplane_boundary_trace, generate_cyclic_eviction_trace
from src.vector_dynamic_visualizer import DynamicVisualizer

def run_visualization():
    print("Running Vector Stress Visualizations...")

    os.makedirs("figures", exist_ok=True)

    print("Generating Hyperplane Boundary Trace Plot...")
    trace_hp = generate_hyperplane_boundary_trace(n_dims=2, capacity=1.0, n_items=20)
    DynamicVisualizer.plot_hyperplane_trajectory(
        trace=trace_hp,
        capacities=[1.0, 1.0],
        filename="figures/stress_hyperplane.png"
    )

    print("Generating Cyclic Eviction Trace Plot...")
    trace_cyclic = generate_cyclic_eviction_trace(n_dims=2, capacity=1.0, n_cycles=5)
    DynamicVisualizer.plot_hyperplane_trajectory(
        trace=trace_cyclic,
        capacities=[1.0, 1.0],
        filename="figures/stress_cyclic_eviction.png"
    )

    print("Plots saved to figures/")

if __name__ == "__main__":
    run_visualization()
