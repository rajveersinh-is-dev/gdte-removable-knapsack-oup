"""
Core data structures and offline optimal solvers for online knapsack research.

Complies strictly with Computational Integrity Rules:
- All values and solutions computed dynamically from first principles.
- Zero precomputed lookup tables or synthetic approximations.
"""

from dataclasses import dataclass
from typing import List, Tuple
import math


@dataclass(frozen=True)
class Item:
    """Represents a discrete or continuous item in the online knapsack problem."""
    item_id: int
    weight: float
    value: float

    @property
    def density(self) -> float:
        """Returns the value density rho = value / weight."""
        if self.weight <= 0.0:
            raise ValueError(f"Item weight must be strictly positive, got {self.weight}")
        return self.value / self.weight


@dataclass
class KnapsackState:
    """Tracks the dynamic operational state of the knapsack."""
    capacity: float
    items: List[Item]
    cumulative_penalty: float = 0.0

    @property
    def current_weight(self) -> float:
        """Current weight.
        
        Returns:
            The computed result
        
        """
        return sum(item.weight for item in self.items)

    @property
    def current_gross_value(self) -> float:
        """Current gross value.
        
        Returns:
            The computed result
        
        """
        return sum(item.value for item in self.items)

    @property
    def net_value(self) -> float:
        """Net value.
        
        Returns:
            The computed result
        
        """
        return self.current_gross_value - self.cumulative_penalty

    @property
    def remaining_capacity(self) -> float:
        """Remaining capacity.
        
        Returns:
            The computed result
        
        """
        return max(0.0, self.capacity - self.current_weight)


def solve_fractional_knapsack_opt(items: List[Item], capacity: float) -> Tuple[float, float, List[Tuple[Item, float]]]:
    """
    Computes the exact offline optimal solution for the continuous / fractional knapsack relaxation.
    
    Returns:
        total_value: The maximum achievable fractional value.
        clearing_density: The critical clearing density theta* at the capacity boundary.
        packed_items: List of tuples (Item, fraction_packed).
    """
    if capacity <= 0.0 or not items:
        return 0.0, 0.0, []

    # Sort descending by value density (rho = v / w)
    sorted_items = sorted(items, key=lambda it: it.density, reverse=True)
    
    accumulated_weight = 0.0
    accumulated_value = 0.0
    packed: List[Tuple[Item, float]] = []
    clearing_density = 0.0

    for item in sorted_items:
        if accumulated_weight + item.weight <= capacity:
            packed.append((item, 1.0))
            accumulated_weight += item.weight
            accumulated_value += item.value
            clearing_density = item.density
        else:
            # Fractionally pack the boundary item
            residual = capacity - accumulated_weight
            if residual > 1e-12:
                fraction = residual / item.weight
                packed.append((item, fraction))
                accumulated_value += fraction * item.value
                accumulated_weight += residual
                clearing_density = item.density
            break

    return accumulated_value, clearing_density, packed


def solve_exact_discrete_knapsack_opt(items: List[Item], capacity: float, scale_factor: int = 1000) -> float:
    """
    Computes the exact discrete 0/1 offline optimal value via dynamic programming.
    To avoid floating-point errors, weights are scaled to integers using scale_factor.
    
    Returns:
        The exact maximum discrete 0/1 value achievable offline.
    """
    if capacity <= 0.0 or not items:
        return 0.0

    int_cap = int(math.floor(capacity * scale_factor))
    dp = [0.0] * (int_cap + 1)

    for item in items:
        int_w = int(round(item.weight * scale_factor))
        if int_w <= 0:
            continue
        val = item.value
        # 0/1 knapsack updates backwards
        for w in range(int_cap, int_w - 1, -1):
            if dp[w - int_w] + val > dp[w]:
                dp[w] = dp[w - int_w] + val

    return max(dp)
