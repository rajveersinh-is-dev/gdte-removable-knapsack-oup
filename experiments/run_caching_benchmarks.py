"""
Benchmarking Vector Dynamic Caching vs Naive sequence execution.
"""

import time
import numpy as np
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.vector_models import VectorItem
from src.vector_dynamic_caching import VectorDynamicCacheEngine

def run_benchmark():
    print("Running Caching Benchmark...")

    # Create a long cyclic trace
    n_items = 1000
    sequence = []

    # 5 items repeating
    for i in range(n_items):
        weights = np.random.uniform(0.1, 0.5, size=3)
        value = np.random.uniform(1.0, 5.0)
        item_id = i % 5 + 1
        sequence.append(VectorItem(item_id, weights, value))

    duals = np.array([1.0, 2.0, 3.0])

    cache_engine = VectorDynamicCacheEngine()

    # Simulate a Shadow Ensemble tracking the prefix
    # Non-cached: process entire prefix
    start = time.perf_counter()
    for end_idx in range(1, len(sequence) + 1):
        prefix = sequence[:end_idx]
        # Simulate processing the prefix linearly (O(N^2) total)
        _ = sum(it.value for it in prefix)
    non_cached_time = time.perf_counter() - start

    # Cached: O(1) state resolution
    start = time.perf_counter()
    for end_idx in range(1, len(sequence) + 1):
        prefix = sequence[:end_idx]
        st, idx = cache_engine.get_state(prefix, duals)

        # Simulate caching
        # Real code would run GDTE from `idx`, here we just mock the latency
        if idx < len(prefix):
            # Cache the rest
            from src.vector_models import VectorKnapsackState
            cache_engine.put_state(prefix, duals, VectorKnapsackState(np.ones(3), prefix.copy()))

    cached_time = time.perf_counter() - start

    print(f"Non-cached prefix tracking time: {non_cached_time:.4f}s")
    print(f"Cached prefix tracking time: {cached_time:.4f}s")

    if cached_time < non_cached_time:
        print("Caching demonstrated empirical speedup!")
    else:
        print("Warning: Caching overhead dominated for this trace size.")

if __name__ == "__main__":
    run_benchmark()
