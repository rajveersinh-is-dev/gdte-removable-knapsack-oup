import pytest
import numpy as np
from src.adversarial_trace_generator import generate_adversarial_trace

def test_adversarial_trace_generation():
    n_items = 50
    trace = generate_adversarial_trace(n_items=n_items, seed=42)

    # +1 because we append a final massive item
    assert len(trace) == n_items + 1

    # Check that densities are strictly increasing (except for the last massive one which might have a different logic but should still be high)
    densities = [item.value / item.weight for item in trace]
    for i in range(1, n_items):
        assert densities[i] > densities[i-1]

    # Check the final massive item
    final_item = trace[-1]
    assert final_item.weight == 1.0
    assert final_item.value > trace[-2].value
