import pytest
import numpy as np
from src.vector_adversarial_trace_generator import generate_vector_adversarial_trace

def test_vector_adversarial_trace_generation():
    n_items = 50
    n_dims = 3
    trace = generate_vector_adversarial_trace(n_items=n_items, n_dims=n_dims, seed=42)

    assert len(trace) == n_items + 1

    # Check orthogonal bottlenecks
    for i in range(n_items):
        # The loop in generator is 1 to n_items+1, so i inside generator is idx+1
        item = trace[i]
        assert len(item.weights) == n_dims
        heavy_dim = (i + 1) % n_dims
        assert item.weights[heavy_dim] >= 0.5
        for j in range(n_dims):
            if j != heavy_dim:
                assert item.weights[j] <= 0.05

    # Check the final massive item
    final_item = trace[-1]
    assert len(final_item.weights) == n_dims
    for j in range(n_dims):
        assert final_item.weights[j] == 0.9
