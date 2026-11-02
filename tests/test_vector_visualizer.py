"""
Unit tests for Dynamic Multi-Dimensional Visualizer.
"""

import os
from src.vector_models import VectorItem
from src.vector_dynamic_visualizer import DynamicVisualizer

def test_dynamic_visualizer_execution():
    import numpy as np
    trace = [
        VectorItem(1, np.array([0.5, 0.5]), 10.0),
        VectorItem(2, np.array([0.4, 0.4]), 8.0)
    ]
    filename = "test_plot.png"

    import numpy as np
    # This just tests that matplotlib doesn't crash
    DynamicVisualizer.plot_hyperplane_trajectory(trace, np.array([1.0, 1.0]), filename)

    assert os.path.exists(filename)
    os.remove(filename)
