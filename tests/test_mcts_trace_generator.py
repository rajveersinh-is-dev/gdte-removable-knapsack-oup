import pytest
from src.mcts_trace_generator import generate_mcts_adversarial_trace

def test_generate_mcts_adversarial_trace():
    seq = generate_mcts_adversarial_trace(n_dims=2, max_items=2, mcts_iterations=10)
    assert len(seq) > 0
    assert len(seq) <= 2
    for it in seq:
        assert len(it.weights) == 2
