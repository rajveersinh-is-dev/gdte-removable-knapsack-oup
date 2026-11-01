"""
Exact Markov Decision Process (MDP) Core abstractions for Online Removable Knapsack.

This module provides the base classes and backward induction engine for solving
MDPs with exact rational arithmetic using fractions.Fraction.
"""

from fractions import Fraction
from typing import List, Tuple, Dict, Any, Optional, Set
import abc

class State(abc.ABC):
    """Abstract base class for an MDP state."""

    @abc.abstractmethod
    def __hash__(self) -> int:
        pass

    @abc.abstractmethod
    def __eq__(self, other: Any) -> bool:
        pass


class Action(abc.ABC):
    """Abstract base class for an MDP action."""

    @abc.abstractmethod
    def __hash__(self) -> int:
        pass

    @abc.abstractmethod
    def __eq__(self, other: Any) -> bool:
        pass


class MDPEnvironment(abc.ABC):
    """Abstract base class defining the environment transitions and rewards."""

    @abc.abstractmethod
    def get_actions(self, state: State, step: int) -> List[Action]:
        """Returns the list of valid actions from the given state at the given step."""
        pass

    @abc.abstractmethod
    def get_transitions(self, state: State, action: Action, step: int) -> List[Tuple[State, Fraction, Fraction]]:
        """
        Returns a list of (next_state, probability, reward) tuples
        when taking `action` in `state` at `step`.
        The probabilities must sum to 1.
        """
        pass


class BackwardInductionEngine:
    """Exact DP engine for finite-horizon MDPs using backward induction."""

    def __init__(self, env: MDPEnvironment, horizon: int):
        self.env = env
        self.horizon = horizon
        # DP table: value[step][state] -> expected value
        self.value_table: Dict[int, Dict[State, Fraction]] = {t: {} for t in range(horizon + 1)}
        # Policy table: policy[step][state] -> best action
        self.policy_table: Dict[int, Dict[State, Action]] = {t: {} for t in range(horizon)}

    def _evaluate_state_action(self, state: State, action: Action, step: int) -> Fraction:
        """Evaluates the expected value of taking `action` in `state` at `step`."""
        expected_val = Fraction(0)
        transitions = self.env.get_transitions(state, action, step)

        for next_state, prob, reward in transitions:
            # The value of next_state at step+1 must be already computed in self.value_table
            next_val = self.value_table[step + 1].get(next_state, Fraction(0))
            expected_val += prob * (reward + next_val)

        return expected_val

    def solve(self, initial_states: List[State]):
        """
        Runs backward induction.
        Since the state space might be large, we only explore states reachable from initial_states.
        """
        # Step 1: Forward pass to find all reachable states at each step
        reachable_states: Dict[int, Set[State]] = {t: set() for t in range(self.horizon + 1)}
        for s in initial_states:
            reachable_states[0].add(s)

        for t in range(self.horizon):
            for s in reachable_states[t]:
                actions = self.env.get_actions(s, t)
                for a in actions:
                    transitions = self.env.get_transitions(s, a, t)
                    for next_state, prob, _ in transitions:
                        if prob > Fraction(0):
                            reachable_states[t + 1].add(next_state)

        # Step 2: Backward induction
        # At t = horizon, value is 0 for all states
        for s in reachable_states[self.horizon]:
            self.value_table[self.horizon][s] = Fraction(0)

        for t in range(self.horizon - 1, -1, -1):
            for s in reachable_states[t]:
                best_val = Fraction(-1) # Assuming non-negative rewards. Or None.
                best_action = None

                actions = self.env.get_actions(s, t)
                if not actions:
                    self.value_table[t][s] = Fraction(0)
                    continue

                for a in actions:
                    val = self._evaluate_state_action(s, a, t)
                    # Initialize best_val if it's the first action
                    if best_action is None or val > best_val:
                        best_val = val
                        best_action = a

                self.value_table[t][s] = best_val
                self.policy_table[t][s] = best_action

    def get_optimal_value(self, initial_state: State) -> Fraction:
        """Returns the optimal expected value from the initial state."""
        return self.value_table[0].get(initial_state, Fraction(0))
