"""
Parameterized test matrix for the Monte Carlo Tree Search (MCTS) Exact Vector Adversarial Engine.

Ensures that the engine functions correctly across diverse dimensions, maintains
valid node constraints, valid CR, and traverses the combinatorial state space correctly.
"""

import pytest
from fractions import Fraction
from src.mcts_vector_adversarial_search import MCTSAdversarialEngine, MCTSNode

@pytest.mark.parametrize("n_dims", [2, 3, 4, 6])
def test_mcts_adversarial_engine_across_dimensions(n_dims):
    capacities = [Fraction(1) for _ in range(n_dims)]
    max_sequence_length = 3
    engine = MCTSAdversarialEngine(
        n_dims=n_dims,
        capacities=capacities,
        max_sequence_length=max_sequence_length
    )

    # 1. Number of templates should be N + 3 (N orthogonal + 1 dense + 1 sparse + 1 diagonal)
    assert len(engine.item_templates) == n_dims + 3

    # 2. Check items in templates
    for item in engine.item_templates:
        assert len(item.weights) == n_dims

    # 3. Perform a small search
    iterations = 20
    best_cr, best_seq = engine.search(iterations=iterations)

    # CR must be rational, properly scaled, >= 0
    assert isinstance(best_cr, Fraction)
    assert best_cr >= Fraction(0)

    # Sequence length must be bound by max_sequence_length
    assert len(best_seq) <= max_sequence_length

def test_mcts_uct_exploration_constraints():
    capacities = [Fraction(1), Fraction(1)]
    engine = MCTSAdversarialEngine(
        n_dims=2,
        capacities=capacities,
        max_sequence_length=4
    )

    # Do exactly N+3=5 iterations from a fresh root to ensure
    # all initial children are visited exactly once before depth increases
    root = MCTSNode([])

    for _ in range(5):
        leaf = engine._select(root)
        expanded = engine._expand(leaf)
        cr, seq = engine._simulate(expanded)
        engine._backpropagate(expanded, cr, seq)

    assert root.visits == 5
    # Since we have 5 templates, children length is 5
    assert len(root.children) == 5

    # Each child should be visited exactly once due to UCT prioritize unvisited
    for child in root.children:
        assert child.visits == 1
