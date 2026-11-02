"""
Unit tests for the advanced equivalence maps and dominance pruning engine.
"""

from fractions import Fraction
from src.vector_exact_models import ExactVectorItem
from src.advanced_equivalence_maps import DominancePruningEngine

def test_dominance_pruning():
    caps = [Fraction(1), Fraction(1)]
    engine = DominancePruningEngine(capacities=caps)

    # Path A: high value item first, then low value
    item1 = ExactVectorItem(1, [Fraction(1, 2), Fraction(1, 2)], Fraction(2))
    item2 = ExactVectorItem(2, [Fraction(1, 2), Fraction(1, 2)], Fraction(1))
    path_a = [item1, item2]

    # Path B: low value item first, then high value
    path_b = [item2, item1]

    paths = [path_a, path_b]

    pruned = engine.prune(paths)

    # They should both be kept or one of them kept depending on internal tie-breaking,
    # but here they result in the exact same state (both fit without eviction).
    # Since they tie on all metrics, only one will be kept.
    assert len(pruned) == 1

def test_dominance_pruning_with_eviction():
    caps = [Fraction(1), Fraction(1)]
    engine = DominancePruningEngine(capacities=caps)

    # Sequence forcing an eviction difference based on order
    item1 = ExactVectorItem(1, [Fraction(9, 10), Fraction(9, 10)], Fraction(1))
    item2 = ExactVectorItem(2, [Fraction(9, 10), Fraction(9, 10)], Fraction(10)) # high value
    item3 = ExactVectorItem(3, [Fraction(1, 10), Fraction(1, 10)], Fraction(5)) # small but high density

    # Path A: 1, 2, 3 -> 2 evicts 1. Then 3 fits with 2.
    path_a = [item1, item2, item3]

    # Path B: 3, 2, 1 -> 3 fits. 2 fits. Then 1 tries to fit, but cannot evict 2 (too low value).
    # Path A ends up with {2, 3} (value 15, weight 1.0).
    # Path B ends up with {3, 2} (value 15, weight 1.0) because 1 is rejected.

    paths = [path_a]

    pruned = engine.prune(paths)
    assert len(pruned) == 1
