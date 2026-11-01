"""
Unit tests for Exact MDP Core.
"""

from fractions import Fraction
import pytest
from src.exact_mdp_core import State, Action, MDPEnvironment, BackwardInductionEngine

class MockState(State):
    def __init__(self, id_val):
        self.id = id_val
    def __hash__(self):
        return hash(self.id)
    def __eq__(self, other):
        return isinstance(other, MockState) and self.id == other.id

class MockAction(Action):
    def __init__(self, name):
        self.name = name
    def __hash__(self):
        return hash(self.name)
    def __eq__(self, other):
        return isinstance(other, MockAction) and self.name == other.name

class SimpleGridWorld(MDPEnvironment):
    """
    1D Grid world with 3 states: 0, 1, 2.
    Goal is to reach 2.
    Actions: "left", "right".
    Transition success prob = 0.5 (moves), else stays.
    """
    def __init__(self):
        self.states = [MockState(0), MockState(1), MockState(2)]
        self.act_left = MockAction("left")
        self.act_right = MockAction("right")

    def get_actions(self, state, step):
        if state.id == 2:
            return [] # Terminal
        return [self.act_left, self.act_right]

    def get_transitions(self, state, action, step):
        if state.id == 2:
            return []

        prob_success = Fraction(1, 2)
        prob_fail = Fraction(1, 2)

        target_id = state.id
        if action == self.act_left:
            target_id = max(0, state.id - 1)
        else:
            target_id = min(2, state.id + 1)

        reward = Fraction(1) if target_id == 2 and state.id != 2 else Fraction(0)

        return [
            (self.states[target_id], prob_success, reward),
            (self.states[state.id], prob_fail, Fraction(0))
        ]

def test_backward_induction_engine():
    env = SimpleGridWorld()
    engine = BackwardInductionEngine(env, horizon=2)
    initial_state = env.states[0]

    engine.solve([initial_state])

    opt_val = engine.get_optimal_value(initial_state)

    # At t=0, state=0.
    # Horizon = 2 (t=0, t=1).
    # t=1, state=1 -> right -> 0.5 * 1 + 0.5 * 0 = 0.5
    # t=0, state=0 -> right -> 0.5 * V(1, t=1) + 0.5 * V(0, t=1) = 0.5 * 0.5 + 0 = 0.25

    assert opt_val == Fraction(1, 4)
