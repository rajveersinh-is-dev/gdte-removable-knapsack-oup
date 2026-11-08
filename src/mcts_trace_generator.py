"""
MCTS Adversarial Trace Generator.

Wraps the MCTS Adversarial Engine into the standard trace generator interface.
"""

from fractions import Fraction
from typing import List

from src.vector_exact_models import ExactVectorItem
from src.mcts_vector_adversarial_search import MCTSAdversarialEngine

def generate_mcts_adversarial_trace(n_dims: int, max_items: int = 5, mcts_iterations: int = 500) -> List[ExactVectorItem]:
    """
    Generates a mathematically rigorous exact worst-case adversarial sequence using MCTS.
    """
    caps = [Fraction(1) for _ in range(n_dims)]
    engine = MCTSAdversarialEngine(n_dims=n_dims, capacities=caps, max_sequence_length=max_items)

    _, worst_seq = engine.search(iterations=mcts_iterations)

    return worst_seq
