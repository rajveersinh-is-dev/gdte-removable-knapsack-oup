"""
Unit tests for the Numerical Validation framework.
"""

import pytest
from src.numerical_validation import NumericalValidator

def test_generate_ill_conditioned_trace_length():
    validator = NumericalValidator(capacity=1.0)
    items_float, items_exact = validator.generate_ill_conditioned_trace(n_micro_items=10)

    # 1 base item + 10 micro items = 11 items
    assert len(items_float) == 11
    assert len(items_exact) == 11

def test_compare_exact_vs_float_divergence():
    validator = NumericalValidator(capacity=1.0)
    # With 2 micro items, the epsilon is 1e-14. Float greedy has eps=1e-12.
    # Therefore, 1.0 + 1e-14 <= 1.0 + 1e-12 in float logic -> accepts all.
    # Exact logic correctly sees 1 + 1e-14 > 1 -> rejects last.
    # We should observe divergence.
    items_float, items_exact = validator.generate_ill_conditioned_trace(n_micro_items=2)

    divergence = validator.compare_exact_vs_float(items_float, items_exact)
    assert divergence is True
