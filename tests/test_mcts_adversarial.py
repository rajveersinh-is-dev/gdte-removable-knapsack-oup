import pytest
from fractions import Fraction
from src.mcts_vector_adversarial_search import MCTSAdversarialEngine, MCTSNode

def test_mcts_initialization():
    caps = [Fraction(1), Fraction(1)]
    engine = MCTSAdversarialEngine(n_dims=2, capacities=caps, max_sequence_length=3)

    assert len(engine.item_templates) == 5 # 2 orthogonal + dense + sparse + diagonal

def test_mcts_node_expansion():
    root = MCTSNode([])
    caps = [Fraction(1), Fraction(1)]
    engine = MCTSAdversarialEngine(n_dims=2, capacities=caps, max_sequence_length=3)

    # Expand root
    child = engine._expand(root)
    assert len(root.children) == 5
    assert child in root.children
    assert child.visits == 0

def test_mcts_simulation():
    caps = [Fraction(1), Fraction(1)]
    engine = MCTSAdversarialEngine(n_dims=2, capacities=caps, max_sequence_length=3)

    root = MCTSNode([])
    cr, seq = engine._simulate(root)

    assert len(seq) == 3
    assert isinstance(cr, Fraction)
    assert cr >= Fraction(0)

def test_mcts_backpropagation():
    caps = [Fraction(1), Fraction(1)]
    engine = MCTSAdversarialEngine(n_dims=2, capacities=caps, max_sequence_length=3)

    root = MCTSNode([])
    child = engine._expand(root)

    cr = Fraction(5, 2)
    seq = child.state_sequence + [] # stub

    engine._backpropagate(child, cr, seq)

    assert child.visits == 1
    assert child.total_reward == 2.5
    assert child.max_cr_fraction == Fraction(5, 2)

    assert root.visits == 1
    assert root.total_reward == 2.5
    assert root.max_cr_fraction == Fraction(5, 2)

def test_mcts_search_execution():
    caps = [Fraction(1), Fraction(1), Fraction(1)]
    engine = MCTSAdversarialEngine(n_dims=3, capacities=caps, max_sequence_length=2)

    best_cr, best_seq = engine.search(iterations=10)

    assert best_cr >= Fraction(0)
    assert len(best_seq) > 0
    assert len(best_seq) <= 2
