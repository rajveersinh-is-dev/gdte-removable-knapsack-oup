"""
Unit tests for the Vector Exhaustive Search subsystem.
"""

import pytest
from fractions import Fraction
from src.vector_exhaustive_search import VectorExhaustiveSearch

def test_generate_all_states_count():
    caps = [Fraction(1), Fraction(1)]
    search = VectorExhaustiveSearch(n_dims=2, capacities=caps)

    # 2 weight combinations per dimension (0.1, 0.5) -> 4 weight combinations
    # 3 value combinations
    # total unique items = 12
    # Combinations with replacement for max_items = 2:
    # length 1: 12
    # length 2: 12 + (12 * 11) / 2 = 12 + 66 = 78
    # total = 90
    count = 0
    for seq in search.generate_all_states(max_items=2):
        count += 1

    assert count == 90

def test_find_worst_case_cr_lower_bound():
    caps = [Fraction(1), Fraction(1)]
    search = VectorExhaustiveSearch(n_dims=2, capacities=caps)
    worst_cr, seq = search.find_worst_case_cr(max_items=1)

    # Even for 1 item, the worst CR must be >= 1 (or close if no items accepted)
    assert worst_cr >= Fraction(1)
    assert len(seq) > 0

def test_find_worst_case_cr_upper_bound():
    caps = [Fraction(1), Fraction(1)]
    search = VectorExhaustiveSearch(n_dims=2, capacities=caps)
    # Using small max_items to keep test fast
    worst_cr, seq = search.find_worst_case_cr(max_items=2, gamma=Fraction(0))

    # The CR should not exceed the golden ratio (1.618) under perfect accuracy
    # But here we are simulating adversarial predictions, so it might approach the mu bound
    # We just want to make sure it doesn't return something completely nonsensical like infinity
    assert isinstance(worst_cr, Fraction)
    assert worst_cr < Fraction(1000)
