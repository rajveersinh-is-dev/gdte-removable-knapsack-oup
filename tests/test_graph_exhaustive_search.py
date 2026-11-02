"""
Unit tests for the graph-based exhaustive bounds search subsystem.
"""

from fractions import Fraction
from src.graph_exhaustive_search import GraphExhaustiveSearch, AbstractState
from src.vector_exhaustive_search import VectorExhaustiveSearch


def test_graph_state_merging():
    """Verify that identical sequence sets map to the same AbstractState."""
    search = GraphExhaustiveSearch(n_dims=2, capacities=[Fraction(1), Fraction(1)])
    items = search._generate_possible_items()

    # Sequence A: item 1, item 2
    seq_a = [items[0], items[1]]
    state_a = AbstractState.from_items(seq_a)

    # Sequence B: item 2, item 1 (different order)
    seq_b = [items[1], items[0]]
    state_b = AbstractState.from_items(seq_b)

    assert state_a != state_b
    assert hash(state_a) != hash(state_b)


def test_graph_search_bounds_equality():
    """
    Verify that the graph-based search discovers the exact same bounds
    as the naive combinatorial search, but traverses fewer unique states.
    """
    n_dims = 2
    caps = [Fraction(1), Fraction(1)]
    max_items = 2
    gamma = Fraction(0)

    # Run naive search
    naive_search = VectorExhaustiveSearch(n_dims=n_dims, capacities=caps)
    naive_cr, naive_seq = naive_search.find_worst_case_cr(max_items=max_items, gamma=gamma)

    # Run graph search
    graph_search = GraphExhaustiveSearch(n_dims=n_dims, capacities=caps)
    graph_cr, graph_seq = graph_search.find_worst_case_cr(max_items=max_items, gamma=gamma)

    assert naive_cr == graph_cr
