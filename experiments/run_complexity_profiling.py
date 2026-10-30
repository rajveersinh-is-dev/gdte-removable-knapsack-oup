"""
Empirical complexity profiling for Exact vs Float algorithms.
"""

import time
import json
import os
import sys
import numpy as np
from fractions import Fraction
import random

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.branch_and_bound import solve_bb_exact_scalar, solve_bb_exact_vector
from src.exact_models import ExactItem
from src.vector_exact_models import ExactVectorItem
from src.vector_models import VectorItem
from src.vector_gdte import VectorGuardedDualThresholdEviction
from src.complexity_analyzer import fit_power_law_complexity

def profile_exact_scalar():
    print("Profiling Exact Scalar B&B...")
    n_values = [5, 8, 11, 14, 17]
    times = []

    for n in n_values:
        random.seed(42)
        items = []
        for i in range(1, n + 1):
            w = round(random.uniform(0.1, 0.4), 2)
            v = round(random.uniform(0.5, 2.0), 2)
            items.append(ExactItem(i, Fraction(str(w)), Fraction(str(v))))

        t0 = time.time()
        solve_bb_exact_scalar(items, Fraction(1))
        t1 = time.time()
        times.append(t1 - t0)

    a, b, r2 = fit_power_law_complexity(n_values, times)
    print(f"  Exact Scalar: O(N^{b:.2f}), R^2 = {r2:.4f}")
    return {"n_values": n_values, "times": times, "b": b, "r2": r2}

def profile_exact_vector():
    print("Profiling Exact Vector B&B (2D)...")
    n_values = [5, 7, 9, 11, 13]
    times = []

    for n in n_values:
        np.random.seed(42)
        items = []
        for i in range(1, n + 1):
            w1 = round(np.random.uniform(0.1, 0.4), 2)
            w2 = round(np.random.uniform(0.1, 0.4), 2)
            v = round(np.random.uniform(0.5, 2.0), 2)
            items.append(ExactVectorItem(i, [Fraction(str(w1)), Fraction(str(w2))], Fraction(str(v))))

        t0 = time.time()
        solve_bb_exact_vector(items, [Fraction(1), Fraction(1)])
        t1 = time.time()
        times.append(t1 - t0)

    a, b, r2 = fit_power_law_complexity(n_values, times)
    print(f"  Exact Vector: O(N^{b:.2f}), R^2 = {r2:.4f}")
    return {"n_values": n_values, "times": times, "b": b, "r2": r2}

def profile_float_vector_gdte():
    print("Profiling Float64 Vector GDTE (2D)...")
    n_values = [1000, 2500, 5000, 7500, 10000]
    times = []

    for n in n_values:
        np.random.seed(42)
        items = []
        for i in range(1, n + 1):
            w = np.random.uniform(0.01, 0.1, size=2)
            v = np.random.uniform(0.5, 2.0)
            items.append(VectorItem(i, w, v))

        caps = np.array([1.0, 1.0])
        # Dummy duals for profiling speed
        duals = np.array([1.0, 1.0])

        t0 = time.time()
        gdte = VectorGuardedDualThresholdEviction(caps, duals)
        gdte.process_sequence(items)
        t1 = time.time()
        times.append(t1 - t0)

    a, b, r2 = fit_power_law_complexity(n_values, times)
    print(f"  Float Vector GDTE: O(N^{b:.2f}), R^2 = {r2:.4f}")
    return {"n_values": n_values, "times": times, "b": b, "r2": r2}

if __name__ == "__main__":
    os.makedirs("results", exist_ok=True)

    results = {
        "exact_scalar_bb": profile_exact_scalar(),
        "exact_vector_bb": profile_exact_vector(),
        "float_vector_gdte": profile_float_vector_gdte()
    }

    with open("results/complexity_profiling.json", "w") as f:
        json.dump(results, f, indent=2)

    print("\n[SUCCESS] Complexity profiling completed and saved.")
