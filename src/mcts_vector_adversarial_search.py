"""
Monte Carlo Tree Search (MCTS) Engine for Multi-Dimensional Knapsack Adversarial Sequences.

Circumvents the O(n!) complexity of exact permutation search for extreme dimensions (N >= 6)
by exploring the adversarial sequence space via UCT (Upper Confidence Bound for Trees).
Maintains exact fractional execution for the CR evaluation to guarantee formal verification correctness.
"""

import random
import math
from fractions import Fraction
from typing import List, Tuple, Dict, Any, Optional

from src.vector_exact_models import ExactVectorItem, solve_exact_fractional_vector_knapsack_opt
from src.vector_exact_gdte import ExactVectorGuardedDualThresholdEviction

class MCTSNode:
    def __init__(self, state_sequence: List[ExactVectorItem], parent: Optional['MCTSNode'] = None, action_item: Optional[ExactVectorItem] = None):
        self.state_sequence = state_sequence
        self.parent = parent
        self.action_item = action_item
        self.children: List['MCTSNode'] = []
        self.visits = 0
        self.total_reward = 0.0 # Reward can be float for UCT since it's just a guiding metric

        # Max CR observed in this subtree
        self.max_cr_fraction = Fraction(0)
        self.best_sequence = []

class MCTSAdversarialEngine:
    def __init__(self, n_dims: int, capacities: List[Fraction], max_sequence_length: int = 5):
        self.n_dims = n_dims
        self.capacities = capacities
        self.max_sequence_length = max_sequence_length
        self.exploration_weight = 1.414 # sqrt(2)

        # Generate adversarial item templates to sample from
        self.item_templates = self._generate_item_templates()

    def _generate_item_templates(self) -> List[ExactVectorItem]:
        templates = []
        item_id = 1

        # 1. Orthogonal heavy items (take ~90% of one dimension, 0% of others)
        for d in range(self.n_dims):
            weights = [Fraction(1, 100)] * self.n_dims
            weights[d] = Fraction(9, 10)
            templates.append(ExactVectorItem(item_id, weights, Fraction(1)))
            item_id += 1

        # 2. Dense micro items (take 10% of all dimensions, high value)
        templates.append(ExactVectorItem(item_id, [Fraction(1, 10)] * self.n_dims, Fraction(5)))
        item_id += 1

        # 3. Sparse giant items (take 100% of all dimensions, average value)
        templates.append(ExactVectorItem(item_id, [Fraction(1)] * self.n_dims, Fraction(2)))
        item_id += 1

        # 4. Diagonal items
        templates.append(ExactVectorItem(item_id, [Fraction(1, 2)] * self.n_dims, Fraction(1)))
        item_id += 1

        return templates

    def _evaluate_cr(self, sequence: List[ExactVectorItem]) -> Fraction:
        if not sequence:
            return Fraction(0)

        opt_val, true_duals, _ = solve_exact_fractional_vector_knapsack_opt(sequence, self.capacities)
        if opt_val <= Fraction(0):
            return Fraction(0)

        # Adversarial overestimation of duals
        pred_duals = [d * Fraction(100) + Fraction(1) for d in true_duals]
        gdte = ExactVectorGuardedDualThresholdEviction(self.capacities, pred_duals, gamma=Fraction(0))

        st = gdte.process_sequence(sequence)
        alg_val = st.net_value

        if alg_val <= Fraction(0):
            return Fraction(1, 10**6) # Extremely high penalty if algorithm fails completely

        return opt_val / alg_val

    def _select(self, node: MCTSNode) -> MCTSNode:
        while node.children and len(node.state_sequence) < self.max_sequence_length:
            if not all(c.visits > 0 for c in node.children):
                return node

            # UCT Selection
            best_score = -float('inf')
            best_child = None
            for child in node.children:
                exploit = child.total_reward / child.visits
                explore = self.exploration_weight * math.sqrt(math.log(node.visits) / child.visits)
                score = exploit + explore
                if score > best_score:
                    best_score = score
                    best_child = child

            node = best_child
        return node

    def _expand(self, node: MCTSNode) -> MCTSNode:
        if len(node.state_sequence) >= self.max_sequence_length:
            return node

        # Create all possible children if not already created
        if not node.children:
            for template in self.item_templates:
                new_item = ExactVectorItem(len(node.state_sequence) + 1, template.weights, template.value)
                new_seq = list(node.state_sequence) + [new_item]
                node.children.append(MCTSNode(new_seq, parent=node, action_item=new_item))

        # Pick an unvisited child
        unvisited = [c for c in node.children if c.visits == 0]
        if unvisited:
            return random.choice(unvisited)
        return node

    def _simulate(self, node: MCTSNode) -> Tuple[Fraction, List[ExactVectorItem]]:
        # Random rollout to max depth
        current_seq = list(node.state_sequence)
        while len(current_seq) < self.max_sequence_length:
            template = random.choice(self.item_templates)
            new_item = ExactVectorItem(len(current_seq) + 1, template.weights, template.value)
            current_seq.append(new_item)

        cr = self._evaluate_cr(current_seq)
        return cr, current_seq

    def _backpropagate(self, node: MCTSNode, reward_fraction: Fraction, sequence: List[ExactVectorItem]):
        reward_float = float(reward_fraction)
        while node is not None:
            node.visits += 1
            node.total_reward += reward_float
            if reward_fraction > node.max_cr_fraction:
                node.max_cr_fraction = reward_fraction
                node.best_sequence = list(sequence)
            node = node.parent

    def search(self, iterations: int = 1000) -> Tuple[Fraction, List[ExactVectorItem]]:
        root = MCTSNode([])

        best_overall_cr = Fraction(0)
        best_overall_seq = []

        for _ in range(iterations):
            leaf = self._select(root)
            expanded = self._expand(leaf)
            cr, seq = self._simulate(expanded)
            self._backpropagate(expanded, cr, seq)

            if cr > best_overall_cr:
                best_overall_cr = cr
                best_overall_seq = seq

        return best_overall_cr, best_overall_seq
