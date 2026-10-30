import pytest
from fractions import Fraction
from src.vector_exact_models import ExactVectorItem
from src.vector_exact_baselines import ExactVectorGreedyNoEviction, ExactVectorStaticThreshold

def test_exact_vector_greedy_no_evict():
    caps = [Fraction(1), Fraction(1)]
    greedy = ExactVectorGreedyNoEviction(caps)
    it1 = ExactVectorItem(1, [Fraction(6, 10), Fraction(6, 10)], Fraction(10))
    it2 = ExactVectorItem(2, [Fraction(5, 10), Fraction(5, 10)], Fraction(100))

    st = greedy.process_sequence([it1, it2])
    assert len(st.items) == 1
    assert st.items[0].item_id == 1

def test_exact_vector_static_threshold():
    caps = [Fraction(1), Fraction(1)]
    duals = [Fraction(1), Fraction(1)]
    st_algo = ExactVectorStaticThreshold(caps, duals, threshold=Fraction(2))

    it1 = ExactVectorItem(1, [Fraction(5, 10), Fraction(5, 10)], Fraction(1, 2)) # rho = 0.5 (rejected)
    it2 = ExactVectorItem(2, [Fraction(2, 10), Fraction(2, 10)], Fraction(10))   # rho = 25 (accepted)
    st = st_algo.process_sequence([it1, it2])

    assert len(st.items) == 1
    assert st.items[0].item_id == 2
