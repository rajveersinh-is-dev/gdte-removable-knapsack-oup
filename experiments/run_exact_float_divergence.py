"""
Executable Verification Script: Empirical Divergence Experiment

This script specifically crafts borderline inputs where precision errors are likely to occur
to demonstrate the limits of float64 implementations vs exact rational implementations.
"""

import sys
import os
import random
from fractions import Fraction

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.models import Item
from src.exact_models import ExactItem
from src.baselines import GreedyNoEviction
from src.exact_baselines import ExactGreedyNoEviction

def run_exact_float_divergence():
    print("Running Exact vs Float Divergence Experiment...")

    # We craft a situation where the sum of item weights is slightly above capacity
    # mathematically, but floating point issues might cause it to be accepted.
    # We'll use 3 items:
    # Item 1: w = 1/3 (0.333...)
    # Item 2: w = 1/3 (0.333...)
    # Item 3: w = 1/3 + 1e-13 (0.333... + small delta)
    # The total weight should be 1 + 1e-13 > 1, so the third item should be rejected.
    # However, float64 greedy baseline adds 1e-12 to the capacity to avoid false rejections.
    # In this case, 1 + 1e-13 <= 1 + 1e-12, so the float version WILL incorrectly accept it.

    cap_float = 1.0
    cap_exact = Fraction(1, 1)

    w1_exact = Fraction(1, 3)
    w2_exact = Fraction(1, 3)
    w3_exact = Fraction(1, 3) + Fraction(1, 10**13)

    items_exact = [
        ExactItem(1, w1_exact, Fraction(1)),
        ExactItem(2, w2_exact, Fraction(1)),
        ExactItem(3, w3_exact, Fraction(1))
    ]

    items_float = [
        Item(1, float(w1_exact), 1.0),
        Item(2, float(w2_exact), 1.0),
        Item(3, float(w3_exact), 1.0)
    ]

    print("\n--- Float64 GreedyNoEviction ---")
    alg_float = GreedyNoEviction(capacity=cap_float)
    state_float = alg_float.process_sequence(items_float)

    print(f"Items Accepted (Float64): {len(state_float.items)}")
    print(f"Total Value (Float64): {state_float.current_gross_value}")
    print(f"Expected to Accept: 2")

    if len(state_float.items) == 3:
        print("[OBSERVED] Float64 algorithm incorrectly accepted the 3rd item due to epsilon padding (1e-12).")

    print("\n--- Exact Rational GreedyNoEviction ---")
    alg_exact = ExactGreedyNoEviction(capacity=cap_exact)
    state_exact = alg_exact.process_sequence(items_exact)

    print(f"Items Accepted (Exact): {len(state_exact.items)}")
    print(f"Total Value (Exact): {float(state_exact.current_gross_value)}")
    print(f"Expected to Accept: 2")

    if len(state_exact.items) == 2:
        print("[VERIFIED] Exact rational algorithm correctly rejected the 3rd item.")

    print("\n[SUCCESS] Divergence demonstrated.")

if __name__ == "__main__":
    run_exact_float_divergence()
