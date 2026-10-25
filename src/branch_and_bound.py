"""
Exact Branch-and-Bound Solvers using rational arithmetic.

This module provides exact discrete 0/1 offline optimal solvers for scalar and
multi-dimensional knapsack problems, using `fractions.Fraction` to guarantee
computational integrity in the presence of precision-sensitive boundaries.
"""

from fractions import Fraction
from typing import List, Tuple
from src.exact_models import ExactItem
from src.vector_exact_models import ExactVectorItem


def solve_bb_exact_scalar(items: List[ExactItem], capacity: Fraction) -> Fraction:
    """
    Computes the exact discrete 0/1 offline optimal value for scalar knapsack
    using depth-first branch-and-bound with rational arithmetic.
    """
    # Sort items by value density descending for faster bounding and packing
    sorted_items = sorted(items, key=lambda it: it.density, reverse=True)
    n = len(sorted_items)

    best_value = Fraction(0)

    def get_bound(idx: int, current_weight: Fraction, current_value: Fraction) -> Fraction:
        bound_value = current_value
        rem_cap = capacity - current_weight

        for i in range(idx, n):
            it = sorted_items[i]
            if it.weight <= rem_cap:
                rem_cap -= it.weight
                bound_value += it.value
            else:
                bound_value += it.value * (rem_cap / it.weight)
                break
        return bound_value

    def branch(idx: int, current_weight: Fraction, current_value: Fraction):
        nonlocal best_value

        if current_weight > capacity:
            return

        if current_value > best_value:
            best_value = current_value

        if idx >= n:
            return

        bound = get_bound(idx, current_weight, current_value)
        if bound <= best_value:
            return

        # Branch 1: Include item
        it = sorted_items[idx]
        branch(idx + 1, current_weight + it.weight, current_value + it.value)

        # Branch 2: Exclude item
        branch(idx + 1, current_weight, current_value)

    branch(0, Fraction(0), Fraction(0))
    return best_value


def solve_bb_exact_vector(items: List[ExactVectorItem], capacities: List[Fraction]) -> Fraction:
    """
    Computes the exact discrete 0/1 offline optimal value for multi-dimensional knapsack
    using depth-first branch-and-bound with rational arithmetic.
    """
    n = len(items)
    n_dims = len(capacities)

    best_value = Fraction(0)

    # Pre-sort items based on sum of weights as a simple heuristic for ordering
    # (could use LP duals for density, but sum of weights is fast)
    def sum_weights_density(item: ExactVectorItem) -> Fraction:
        sum_w = sum(item.weights)
        if sum_w == Fraction(0):
            return Fraction(10**20)
        return item.value / sum_w

    sorted_items = sorted(items, key=sum_weights_density, reverse=True)

    def get_bound(idx: int, current_weights: List[Fraction], current_value: Fraction) -> Fraction:
        # Calculate independent 1D Dantzig bounds for each dimension and take the minimum
        min_bound = None

        for d in range(n_dims):
            rem_cap = capacities[d] - current_weights[d]
            bound_val = current_value

            # Sort remaining items by density in dimension d
            rem_items = sorted_items[idx:]

            def dim_density(it: ExactVectorItem) -> Fraction:
                w = it.weights[d]
                if w == Fraction(0):
                    return Fraction(10**20)
                return it.value / w

            dim_sorted_items = sorted(rem_items, key=dim_density, reverse=True)

            for it in dim_sorted_items:
                w = it.weights[d]
                if w <= rem_cap:
                    rem_cap -= w
                    bound_val += it.value
                else:
                    if w > Fraction(0):
                        bound_val += it.value * (rem_cap / w)
                    break

            if min_bound is None or bound_val < min_bound:
                min_bound = bound_val

        return min_bound if min_bound is not None else current_value

    def branch(idx: int, current_weights: List[Fraction], current_value: Fraction):
        nonlocal best_value

        for d in range(n_dims):
            if current_weights[d] > capacities[d]:
                return

        if current_value > best_value:
            best_value = current_value

        if idx >= n:
            return

        bound = get_bound(idx, current_weights, current_value)
        if bound <= best_value:
            return

        it = sorted_items[idx]

        # Branch 1: Include item
        new_weights = [current_weights[d] + it.weights[d] for d in range(n_dims)]
        branch(idx + 1, new_weights, current_value + it.value)

        # Branch 2: Exclude item
        branch(idx + 1, current_weights, current_value)

    branch(0, [Fraction(0)] * n_dims, Fraction(0))
    return best_value
