"""
Sequence Prefix-Trie Cache Engine

Memoizes exact multi-dimensional knapsack states (VectorKnapsackState) across
varying predictions in the ShadowEnsemble. Since multiple shadow instances track
the exact same sequence under different static dual predictions, long cyclic
non-stationary sequences can be incredibly slow if fully re-evaluated.
This cache provides O(1) state resolution for matching prefixes.
"""

from typing import Dict, Any, List, Optional, Tuple
import numpy as np
from src.vector_models import VectorKnapsackState, VectorItem

class CacheNode:
    def __init__(self):
        # We index edges by (item_id, dual_prices_hash)
        self.children: Dict[tuple, 'CacheNode'] = {}
        # Stores the state of the knapsack at this prefix
        self.state: Optional[VectorKnapsackState] = None

def _hash_array(arr: np.ndarray) -> tuple:
    # Small helper to make predictions hashable (rounded to avoid floating point strictness issues)
    return tuple(np.round(arr, decimals=6))

class VectorDynamicCacheEngine:
    def __init__(self):
        self.root = CacheNode()

    def get_state(self, sequence: List[VectorItem], predicted_duals: np.ndarray) -> Tuple[Optional[VectorKnapsackState], int]:
        """
        Walks the trie using the sequence. Returns the last cached state found
        and the index in the sequence where caching stopped.
        """
        curr = self.root
        last_valid_state = None
        last_valid_idx = 0

        duals_hash = _hash_array(predicted_duals)

        for i, item in enumerate(sequence):
            edge_key = (item.item_id, duals_hash)
            if edge_key in curr.children:
                curr = curr.children[edge_key]
                if curr.state is not None:
                    last_valid_state = curr.state
                    last_valid_idx = i + 1
            else:
                break

        # We MUST return a deep copy if we are going to mutate it,
        # but in this framework state items lists are usually mutated, so we copy.
        if last_valid_state is not None:
            state_copy = VectorKnapsackState(
                capacities=last_valid_state.capacities.copy(),
                items=last_valid_state.items.copy(),
                cumulative_penalty=last_valid_state.cumulative_penalty
            )
            return state_copy, last_valid_idx

        return None, 0

    def put_state(self, sequence_prefix: List[VectorItem], predicted_duals: np.ndarray, state: VectorKnapsackState):
        """
        Saves the state at the given sequence prefix.
        """
        curr = self.root
        duals_hash = _hash_array(predicted_duals)

        for item in sequence_prefix:
            edge_key = (item.item_id, duals_hash)
            if edge_key not in curr.children:
                curr.children[edge_key] = CacheNode()
            curr = curr.children[edge_key]

        # Store a copy so future mutations don't corrupt the cache
        curr.state = VectorKnapsackState(
            capacities=state.capacities.copy(),
            items=state.items.copy(),
            cumulative_penalty=state.cumulative_penalty
        )
