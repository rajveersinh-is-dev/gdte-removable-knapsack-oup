"""
MDP formulation for Multi-dimensional Vector Removable Knapsack.
"""

from fractions import Fraction
from typing import List, Tuple, Dict, Any, Optional
from src.exact_mdp_core import State, Action, MDPEnvironment
from src.vector_exact_models import ExactVectorItem

from collections import OrderedDict

class ExactVectorMDPCacheEngine:
    """
    Deterministic LRU caching subsystem for exact vector MDP generators.
    Memoizes the expensive action generation (which calls powerset evictions)
    for high-dimensional state combinations.
    """
    def __init__(self, max_size: int = 10000):
        self.max_size = max_size
        self.lru_cache: OrderedDict[tuple, List[Action]] = OrderedDict()

    def get_actions(self, packed_items: Tuple[ExactVectorItem, ...], arriving_item: Optional[ExactVectorItem]) -> Optional[List[Action]]:
        key = (packed_items, arriving_item)
        if key in self.lru_cache:
            self.lru_cache.move_to_end(key)
            return self.lru_cache[key]
        return None

    def put_actions(self, packed_items: Tuple[ExactVectorItem, ...], arriving_item: Optional[ExactVectorItem], actions: List[Action]):
        key = (packed_items, arriving_item)
        self.lru_cache[key] = actions
        if len(self.lru_cache) > self.max_size:
            self.lru_cache.popitem(last=False)

class AugmentedVectorState(State):
    """
    Augments the packed items state with the newly arriving item at time t.
    """
    def __init__(self, packed_items: Tuple[ExactVectorItem, ...], arriving_item: Optional[ExactVectorItem]):
        self.packed_items = tuple(sorted(packed_items, key=lambda x: x.item_id))
        self.arriving_item = arriving_item

    def __hash__(self) -> int:
        return hash((self.packed_items, self.arriving_item))

    def __eq__(self, other: Any) -> bool:
        if not isinstance(other, AugmentedVectorState):
            return False
        return self.packed_items == other.packed_items and self.arriving_item == other.arriving_item

class VectorKnapsackAction(Action):
    """
    Action for vector knapsack.
    """
    def __init__(self, accept: bool, evicted_items: Tuple[ExactVectorItem, ...] = ()):
        self.accept = accept
        self.evicted_items = tuple(sorted(evicted_items, key=lambda x: x.item_id))

    def __hash__(self) -> int:
        return hash((self.accept, self.evicted_items))

    def __eq__(self, other: Any) -> bool:
        if not isinstance(other, VectorKnapsackAction):
            return False
        return self.accept == other.accept and self.evicted_items == other.evicted_items

class VectorKnapsackMDP(MDPEnvironment):
    """
    Environment for Vector Removable Knapsack.
    """
    def __init__(
        self,
        capacities: List[Fraction],
        arrival_distributions: List[Dict[ExactVectorItem, Fraction]],
        gamma: Fraction
    ):
        self.capacities = capacities
        self.n_dims = len(capacities)
        self.arrival_distributions = arrival_distributions
        self.horizon = len(arrival_distributions)
        self.gamma = gamma
        self.action_cache = ExactVectorMDPCacheEngine(max_size=10000)

    def _get_valid_eviction_subsets(
        self,
        packed_items: Tuple[ExactVectorItem, ...],
        packed_weights: List[Fraction],
        arriving_weights: List[Fraction]
    ) -> List[Tuple[ExactVectorItem, ...]]:
        import itertools
        valid_subsets = []
        n = len(packed_items)

        for r in range(n + 1):
            for subset in itertools.combinations(packed_items, r):
                # Calculate weights after eviction
                evicted_weights = [Fraction(0) for _ in range(self.n_dims)]
                for item in subset:
                    for d in range(self.n_dims):
                        evicted_weights[d] += item.weights[d]

                can_fit = True
                for d in range(self.n_dims):
                    if packed_weights[d] - evicted_weights[d] + arriving_weights[d] > self.capacities[d]:
                        can_fit = False
                        break

                if can_fit:
                    valid_subsets.append(subset)

        return valid_subsets

    def get_actions(self, state: State, step: int) -> List[Action]:
        assert isinstance(state, AugmentedVectorState)

        cached_actions = self.action_cache.get_actions(state.packed_items, state.arriving_item)
        if cached_actions is not None:
            return cached_actions

        actions = [VectorKnapsackAction(accept=False)]

        if state.arriving_item is None:
            self.action_cache.put_actions(state.packed_items, state.arriving_item, actions)
            return actions

        arriving = state.arriving_item
        packed_weights = [Fraction(0) for _ in range(self.n_dims)]
        for item in state.packed_items:
            for d in range(self.n_dims):
                packed_weights[d] += item.weights[d]

        can_fit_freely = True
        for d in range(self.n_dims):
            if packed_weights[d] + arriving.weights[d] > self.capacities[d]:
                can_fit_freely = False
                break

        if can_fit_freely:
            actions.append(VectorKnapsackAction(accept=True, evicted_items=()))
        else:
            valid_evictions = self._get_valid_eviction_subsets(state.packed_items, packed_weights, arriving.weights)
            for evict_set in valid_evictions:
                actions.append(VectorKnapsackAction(accept=True, evicted_items=evict_set))

        self.action_cache.put_actions(state.packed_items, state.arriving_item, actions)
        return actions

    def get_transitions(self, state: State, action: Action, step: int) -> List[Tuple[State, Fraction, Fraction]]:
        assert isinstance(state, AugmentedVectorState)
        assert isinstance(action, VectorKnapsackAction)

        arriving = state.arriving_item

        if not action.accept or arriving is None:
            next_packed = state.packed_items
            reward = Fraction(0)
        else:
            next_packed_list = list(state.packed_items)
            evicted_val = Fraction(0)
            for item in action.evicted_items:
                next_packed_list.remove(item)
                evicted_val += item.value
            next_packed_list.append(arriving)
            next_packed = tuple(next_packed_list)

            reward = arriving.value - (Fraction(1) + self.gamma) * evicted_val

        transitions = []
        if step + 1 < self.horizon:
            for next_item, prob in self.arrival_distributions[step + 1].items():
                if prob > Fraction(0):
                    next_state = AugmentedVectorState(next_packed, next_item)
                    transitions.append((next_state, prob, reward))
        else:
            next_state = AugmentedVectorState(next_packed, None)
            transitions.append((next_state, Fraction(1), reward))

        return transitions
