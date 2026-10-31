"""
Unit tests for the deductive symbolic proof engine.
"""

import pytest
from src.vector_symbolic_proof import prove_vector_bound

def test_prove_vector_bound_golden_ratio():
    # For gamma = 0, mu(0) = (1 + sqrt(5))/2 = 1.6180339887...
    result = prove_vector_bound(0.0)
    assert abs(result - 1.6180339887) < 1e-6

def test_prove_vector_bound_nonzero_gamma():
    # For gamma = 1, mu(1) = (1 + sqrt(9))/2 = 2.0
    result = prove_vector_bound(1.0)
    assert abs(result - 2.0) < 1e-6
