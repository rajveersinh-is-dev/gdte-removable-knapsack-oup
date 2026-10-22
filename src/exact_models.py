"""
Exact arithmetic models for mathematical verification of online knapsack algorithms.

Utilizes Python's fractions.Fraction to eliminate float64 precision errors,
providing an infallible ground-truth oracle.
"""

from fractions import Fraction
from dataclasses import dataclass
from typing import List, Tuple


@dataclass(frozen=True)
class ExactItem:
    """Represents an item with exact rational arithmetic."""
    item_id: int
    weight: Fraction
    value: Fraction

    @property
    def density(self) -> Fraction:
        if self.weight <= 0:
            raise ValueError(f"Item weight must be strictly positive, got {self.weight}")
        return self.value / self.weight


@dataclass
class ExactKnapsackState:
    """Tracks knapsack state using exact rational arithmetic."""
    capacity: Fraction
    items: List[ExactItem]
    cumulative_penalty: Fraction = Fraction(0, 1)

    @property
    def current_weight(self) -> Fraction:
        return sum((item.weight for item in self.items), Fraction(0, 1))

    @property
    def current_gross_value(self) -> Fraction:
        return sum((item.value for item in self.items), Fraction(0, 1))

    @property
    def net_value(self) -> Fraction:
        return self.current_gross_value - self.cumulative_penalty

    @property
    def remaining_capacity(self) -> Fraction:
        return max(Fraction(0, 1), self.capacity - self.current_weight)


def solve_exact_fractional_knapsack_opt(items: List[ExactItem], capacity: Fraction) -> Tuple[Fraction, Fraction, List[Tuple[ExactItem, Fraction]]]:
    """
    Computes exact offline optimal solution for continuous / fractional knapsack.
    """
    if capacity <= 0 or not items:
        return Fraction(0, 1), Fraction(0, 1), []

    sorted_items = sorted(items, key=lambda it: it.density, reverse=True)

    accumulated_weight = Fraction(0, 1)
    accumulated_value = Fraction(0, 1)
    packed: List[Tuple[ExactItem, Fraction]] = []
    clearing_density = Fraction(0, 1)

    for item in sorted_items:
        if accumulated_weight + item.weight <= capacity:
            packed.append((item, Fraction(1, 1)))
            accumulated_weight += item.weight
            accumulated_value += item.value
            clearing_density = item.density
        else:
            residual = capacity - accumulated_weight
            if residual > 0:
                fraction = residual / item.weight
                packed.append((item, fraction))
                accumulated_value += fraction * item.value
                accumulated_weight += residual
                clearing_density = item.density
            break

    return accumulated_value, clearing_density, packed
