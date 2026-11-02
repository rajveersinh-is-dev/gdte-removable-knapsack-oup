"""
Graph-based exhaustive search subsystem for exact bounds exploration.

Constructs a Directed Acyclic Graph (DAG) of knapsack states, merging
equivalent states to drastically prune the exponential search space
inherent in naive sequence enumeration.
"""

from fractions import Fraction
from typing import List, Tuple, Dict, Set, Iterator
import itertools
from dataclasses import dataclass
from src.vector_exact_models import ExactVectorItem, solve_exact_fractional_vector_knapsack_opt
from src.vector_exact_gdte import ExactVectorGuardedDualThresholdEviction


@dataclass(frozen=True)
class AbstractState:
    """
    An abstract representation of a knapsack state to enable graph merging.
    Equivalent states are merged based on the exact set of items.
    """
    item_ids: frozenset

    @staticmethod
    def from_items(items: List[ExactVectorItem]) -> 'AbstractState':
        return AbstractState(frozenset(it.item_id for it in items))


class GraphExhaustiveSearch:
    def __init__(self, n_dims: int, capacities: List[Fraction]):
        self.n_dims = n_dims
        self.capacities = capacities
        self.possible_items = self._generate_possible_items()

    def _generate_possible_items(self) -> List[ExactVectorItem]:
        """Generates a small fixed set of discrete items."""
        possible_weights = [Fraction(1, 10), Fraction(1, 2)]
        possible_values = [Fraction(1, 2), Fraction(1), Fraction(2)]

        items = []
        item_id_counter = 1

        weight_combinations = list(itertools.product(possible_weights, repeat=self.n_dims))

        for w_comb in weight_combinations:
            for v in possible_values:
                items.append(ExactVectorItem(item_id_counter, list(w_comb), v))
                item_id_counter += 1

        return items

    def generate_all_paths(self, max_items: int) -> Iterator[List[ExactVectorItem]]:
        """
        Explores the state space up to `max_items` depth using a DAG approach,
        yielding unique valid item sequences that lead to distinct states.
        """
        # (current_sequence, abstract_state)
        queue: List[Tuple[List[ExactVectorItem], AbstractState]] = [([], AbstractState(frozenset()))]
        visited_states: Set[AbstractState] = set()

        while queue:
            current_seq, current_state = queue.pop(0)

            if current_seq:
                yield current_seq

            if len(current_seq) >= max_items:
                continue

            # Expand next possible items
            for next_item in self.possible_items:
                new_seq = current_seq + [next_item]
                new_state = AbstractState.from_items(new_seq)

                if new_state not in visited_states:
                    visited_states.add(new_state)
                    queue.append((new_seq, new_state))

    def find_worst_case_cr(self, max_items: int = 4, gamma: Fraction = Fraction(0)) -> Tuple[Fraction, List[ExactVectorItem]]:
        """
        Finds the absolute worst-case competitive ratio using graph exploration.
        """
        worst_cr = Fraction(0)
        worst_sequence = []

        for sequence in self.generate_all_paths(max_items):
            # Compute offline optimal
            opt_val, true_duals, _ = solve_exact_fractional_vector_knapsack_opt(sequence, self.capacities)

            if opt_val == Fraction(0):
                continue

            # Overestimate predictions
            pred_duals = [d * Fraction(100) + Fraction(1) for d in true_duals]

            # Run Exact Vector GDTE
            gdte = ExactVectorGuardedDualThresholdEviction(self.capacities, pred_duals, gamma=gamma)
            state = gdte.process_sequence(sequence)

            alg_val = state.net_value
            if alg_val <= Fraction(0):
                alg_val = Fraction(1, 10**6)

            cr = opt_val / alg_val
            if cr > worst_cr:
                worst_cr = cr
                worst_sequence = sequence

        return worst_cr, worst_sequence
