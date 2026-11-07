"""
Tests for parallel vector exhaustive search to ensure mathematical parity with sequential.
"""

from fractions import Fraction
from src.parallel_vector_exhaustive_search import ParallelVectorExhaustiveSearch
from src.vector_exhaustive_search import VectorExhaustiveSearch

def test_parallel_exhaustive_search_parity():
    # 2D case, small depth to keep test fast
    caps = [Fraction(1), Fraction(1)]
    max_items = 2
    gamma = Fraction(0)

    # Run sequential
    seq_search = VectorExhaustiveSearch(2, caps)
    seq_cr, seq_seq = seq_search.find_worst_case_cr(max_items=max_items, gamma=gamma)

    # Run parallel
    par_search = ParallelVectorExhaustiveSearch(2, caps, num_processes=2)
    par_cr, par_seq = par_search.find_worst_case_cr_parallel(max_items=max_items, gamma=gamma)

    # Compare outputs - CR should be identical.
    # The actual sequence might differ if there are multiple sequences with the exact same worst CR.
    # However, since they evaluate the same permutations, the maximal fraction should strictly match.
    assert seq_cr == par_cr
