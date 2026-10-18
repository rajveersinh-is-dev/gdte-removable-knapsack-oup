"""
Unit tests for core models and offline knapsack solvers.
"""

import pytest
from src.models import Item, KnapsackState, solve_fractional_knapsack_opt, solve_exact_discrete_knapsack_opt


def test_item_properties():
    item = Item(item_id=1, weight=0.2, value=1.0)
    assert item.weight == 0.2
    assert item.value == 1.0
    assert abs(item.density - 5.0) < 1e-9

    with pytest.raises(ValueError):
        _ = Item(item_id=2, weight=0.0, value=1.0).density


def test_knapsack_state():
    state = KnapsackState(capacity=1.0, items=[])
    assert state.current_weight == 0.0
    assert state.current_gross_value == 0.0
    assert state.net_value == 0.0
    assert state.remaining_capacity == 1.0

    state.items.append(Item(1, 0.4, 2.0))
    state.items.append(Item(2, 0.3, 1.5))
    state.cumulative_penalty = 0.5

    assert abs(state.current_weight - 0.7) < 1e-9
    assert abs(state.current_gross_value - 3.5) < 1e-9
    assert abs(state.net_value - 3.0) < 1e-9
    assert abs(state.remaining_capacity - 0.3) < 1e-9


def test_fractional_knapsack_opt():
    items = [
        Item(1, 0.4, 2.0),  # rho = 5.0
        Item(2, 0.5, 4.0),  # rho = 8.0
        Item(3, 0.3, 0.6),  # rho = 2.0
    ]
    # Sorted by density: Item 2 (w=0.5, v=4.0), Item 1 (w=0.4, v=2.0), Item 3 (w=0.3, v=0.6)
    # Under capacity 1.0:
    # Item 2 (w=0.5, v=4.0) -> cap remaining 0.5
    # Item 1 (w=0.4, v=2.0) -> cap remaining 0.1
    # Item 3 (w=0.1 / 0.3 = 1/3, v=0.6 * 1/3 = 0.2)
    # Total value = 4.0 + 2.0 + 0.2 = 6.2
    # Clearing density = 2.0
    val, clearing_rho, packed = solve_fractional_knapsack_opt(items, capacity=1.0)
    assert abs(val - 6.2) < 1e-9
    assert abs(clearing_rho - 2.0) < 1e-9
    assert len(packed) == 3


def test_discrete_knapsack_opt():
    items = [
        Item(1, 0.4, 2.0),
        Item(2, 0.5, 4.0),
        Item(3, 0.3, 1.0),
    ]
    # Combinations fitting in cap 1.0:
    # (1, 2) w=0.9, v=6.0
    # (1, 3) w=0.7, v=3.0
    # (2, 3) w=0.8, v=5.0
    # Best = 6.0
    val = solve_exact_discrete_knapsack_opt(items, capacity=1.0, scale_factor=100)
    assert abs(val - 6.0) < 1e-9
