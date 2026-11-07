"""
Tests for the optimized Pareto Frontier engine.
"""

from fractions import Fraction
from src.pareto_frontier_engine import dominates, filter_pareto_naive, extract_pareto_frontier

def test_dominates():
    # val_a, pen_a, weights_a, val_b, pen_b, weights_b

    # A clearly better
    assert dominates(
        Fraction(10), Fraction(0), [Fraction(1)],
        Fraction(5), Fraction(1), [Fraction(2)]
    ) == True

    # B clearly better
    assert dominates(
        Fraction(5), Fraction(1), [Fraction(2)],
        Fraction(10), Fraction(0), [Fraction(1)]
    ) == False

    # Identical
    assert dominates(
        Fraction(10), Fraction(0), [Fraction(1)],
        Fraction(10), Fraction(0), [Fraction(1)]
    ) == True

    # Mixed: A has better value, B has better penalty
    assert dominates(
        Fraction(10), Fraction(1), [Fraction(1)],
        Fraction(5), Fraction(0), [Fraction(1)]
    ) == False

    # Multi-dimensional weights
    assert dominates(
        Fraction(10), Fraction(0), [Fraction(1), Fraction(1)],
        Fraction(10), Fraction(0), [Fraction(2), Fraction(2)]
    ) == True

    assert dominates(
        Fraction(10), Fraction(0), [Fraction(2), Fraction(1)],
        Fraction(10), Fraction(0), [Fraction(1), Fraction(2)]
    ) == False

def test_extract_pareto_frontier():
    # candidates: List[Tuple[Any, Fraction, Fraction, List[Fraction]]]
    c1 = ("A", Fraction(10), Fraction(0), [Fraction(1)])
    c2 = ("B", Fraction(5), Fraction(1), [Fraction(2)]) # Dominated by A
    c3 = ("C", Fraction(10), Fraction(0), [Fraction(2)]) # Dominated by A
    c4 = ("D", Fraction(15), Fraction(2), [Fraction(1)]) # Not dominated, higher value but higher penalty

    frontier = extract_pareto_frontier([c1, c2, c3, c4])

    paths = [f[0] for f in frontier]
    assert "A" in paths
    assert "D" in paths
    assert "B" not in paths
    assert "C" not in paths

    # Test identical items tie breaking
    c5 = ("E", Fraction(10), Fraction(0), [Fraction(1)])
    c6 = ("F", Fraction(10), Fraction(0), [Fraction(1)])

    f2 = extract_pareto_frontier([c5, c6])
    assert len(f2) == 1

def test_filter_pareto_naive_matches_extract():
    c1 = ("A", Fraction(10), Fraction(0), [Fraction(1)])
    c2 = ("B", Fraction(5), Fraction(1), [Fraction(2)])
    c3 = ("C", Fraction(10), Fraction(0), [Fraction(2)])
    c4 = ("D", Fraction(15), Fraction(2), [Fraction(1)])

    candidates = [c1, c2, c3, c4]

    f_naive = filter_pareto_naive(candidates)
    f_extract = extract_pareto_frontier(candidates)

    assert set([f[0] for f in f_naive]) == set([f[0] for f in f_extract])
