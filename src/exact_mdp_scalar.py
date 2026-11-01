"""
MDP formulation for 1D (Scalar) Removable Knapsack.

This defines states, actions, and the environment transitions for the optimal
expected-value DP solver.
"""

from fractions import Fraction
from typing import List, Tuple, Dict, Any, Optional
from src.exact_mdp_core import State, Action, MDPEnvironment
from src.exact_models import ExactItem

class AugmentedScalarState(State):
    """
    Augments the packed items state with the newly arriving item at time t.
    If arriving_item is None, it means the horizon is reached or we are at a dummy initial state.
    """
    def __init__(self, packed_items: Tuple[ExactItem, ...], arriving_item: Optional[ExactItem]):
        self.packed_items = tuple(sorted(packed_items, key=lambda x: x.item_id))
        self.arriving_item = arriving_item

    def __hash__(self) -> int:
        return hash((self.packed_items, self.arriving_item))

    def __eq__(self, other: Any) -> bool:
        if not isinstance(other, AugmentedScalarState):
            return False
        return self.packed_items == other.packed_items and self.arriving_item == other.arriving_item

class KnapsackAction(Action):
    """
    Action: Accept an arriving item by potentially evicting a subset of current items,
    or Reject the arriving item.
    """
    def __init__(self, accept: bool, evicted_items: Tuple[ExactItem, ...] = ()):
        self.accept = accept
        self.evicted_items = tuple(sorted(evicted_items, key=lambda x: x.item_id))

    def __hash__(self) -> int:
        return hash((self.accept, self.evicted_items))

    def __eq__(self, other: Any) -> bool:
        if not isinstance(other, KnapsackAction):
            return False
        return self.accept == other.accept and self.evicted_items == other.evicted_items

class ScalarKnapsackMDP(MDPEnvironment):
    """
    Environment for 1D Removable Knapsack.
    """
    def __init__(
        self,
        capacity: Fraction,
        arrival_distributions: List[Dict[ExactItem, Fraction]],
        gamma: Fraction
    ):
        self.capacity = capacity
        self.arrival_distributions = arrival_distributions
        self.horizon = len(arrival_distributions)
        self.gamma = gamma

    def _get_valid_eviction_subsets(self, packed_items: Tuple[ExactItem, ...], required_capacity: Fraction) -> List[Tuple[ExactItem, ...]]:
        import itertools
        valid_subsets = []
        n = len(packed_items)
        for r in range(n + 1):
            for subset in itertools.combinations(packed_items, r):
                if sum(item.weight for item in subset) >= required_capacity:
                    valid_subsets.append(subset)
        return valid_subsets

    def get_actions(self, state: State, step: int) -> List[Action]:
        assert isinstance(state, AugmentedScalarState)
        actions = [KnapsackAction(accept=False)]

        if state.arriving_item is None:
            return actions

        arriving = state.arriving_item
        packed_weight = sum(item.weight for item in state.packed_items)

        if packed_weight + arriving.weight <= self.capacity:
            actions.append(KnapsackAction(accept=True, evicted_items=()))
        else:
            required_space = packed_weight + arriving.weight - self.capacity
            valid_evictions = self._get_valid_eviction_subsets(state.packed_items, required_space)
            for evict_set in valid_evictions:
                # Can only evict if arriving item value > (1+gamma) * evicted value
                # Note: The MDP optimal policy just needs to know what actions are *legal*.
                # Strict GDTE rules don't constrain the *optimal* offline/MDP policy,
                # but physically we cannot evict unless we have capacity, and the penalty is paid.
                # However, any eviction is a legal action in the MDP, we just pay the penalty in the reward.
                # So we return all valid capacity-clearing subsets.
                actions.append(KnapsackAction(accept=True, evicted_items=evict_set))

        return actions

    def get_transitions(self, state: State, action: Action, step: int) -> List[Tuple[State, Fraction, Fraction]]:
        assert isinstance(state, AugmentedScalarState)
        assert isinstance(action, KnapsackAction)

        arriving = state.arriving_item

        if not action.accept or arriving is None:
            next_packed = state.packed_items
            reward = Fraction(0)
        else:
            # action.accept is True
            next_packed_list = list(state.packed_items)
            evicted_val = Fraction(0)
            for item in action.evicted_items:
                next_packed_list.remove(item)
                evicted_val += item.value
            next_packed_list.append(arriving)
            next_packed = tuple(next_packed_list)

            # Reward is arriving item value minus the penalty on evicted items and minus the original value of evicted items (since we lose them)
            # Actually, the net reward of the step is (value of arriving) - (value of evicted) - gamma*(value of evicted)
            reward = arriving.value - (Fraction(1) + self.gamma) * evicted_val

        # Draw next item
        transitions = []
        if step + 1 < self.horizon:
            for next_item, prob in self.arrival_distributions[step + 1].items():
                if prob > Fraction(0):
                    next_state = AugmentedScalarState(next_packed, next_item)
                    transitions.append((next_state, prob, reward))
        else:
            # Reached end of horizon
            next_state = AugmentedScalarState(next_packed, None)
            transitions.append((next_state, Fraction(1), reward))

        return transitions
