"""
Dynamic Multi-Dimensional Visualizer.

Matplotlib-based trajectory animation framework to plot capacity hyperplanes,
item accept/evict operations, and real-time CR degradation over stress traces.
"""

import matplotlib.pyplot as plt
import numpy as np
from typing import List
from src.vector_models import VectorItem
from src.vector_gdte import VectorGuardedDualThresholdEviction

class DynamicVisualizer:
    @staticmethod
    def plot_hyperplane_trajectory(trace: List[VectorItem], capacities: List[float], filename: str):
        """
        Simulates GDTE on a 2D trace and plots the knapsack state trajectory
        against the capacity hyperplane.
        """
        if len(capacities) != 2:
            raise ValueError("plot_hyperplane_trajectory only supports 2D capacities.")

        gdte = VectorGuardedDualThresholdEviction(
            capacities=np.array(capacities),
            predicted_dual_prices=np.array([100.0, 100.0]), # Force adversarial predictions
            gamma=0.0
        )

        trajectory_x = [0.0]
        trajectory_y = [0.0]

        for item in trace:
            gdte.process_item(item)
            w = gdte.state.current_weights
            trajectory_x.append(w[0])
            trajectory_y.append(w[1])

        fig, ax = plt.subplots(figsize=(8, 8))

        # Plot capacity boundary
        ax.plot([0, capacities[0]], [capacities[1], capacities[1]], 'r--', label='Capacity Limit (Dim 2)')
        ax.plot([capacities[0], capacities[0]], [0, capacities[1]], 'r--', label='Capacity Limit (Dim 1)')

        # Plot trajectory
        ax.plot(trajectory_x, trajectory_y, marker='o', linestyle='-', color='b', label='Knapsack State')

        ax.set_xlim(0, capacities[0] * 1.1)
        ax.set_ylim(0, capacities[1] * 1.1)
        ax.set_xlabel('Weight Dimension 1')
        ax.set_ylabel('Weight Dimension 2')
        ax.set_title('GDTE 2D State Trajectory')
        ax.legend()
        ax.grid(True)

        plt.savefig(filename)
        plt.close()
