"""
Exact Branch-and-Bound algorithm for multi-dimensional knapsack.
Uses rational arithmetic to prevent floating point inaccuracies.
"""
from typing import List, Tuple, Optional
from fractions import Fraction
from src.vector_exact_models import ExactVectorItem, solve_exact_fractional_vector_knapsack_opt

class ExactBranchAndBound:
    def __init__(self, items: List[ExactVectorItem], capacities: List[Fraction]):
        # Sort items by some heuristic, e.g., value density.
        # Since it's multi-dimensional, we can sort by value / sum(weights)
        self.items = sorted(
            items,
            key=lambda it: float(it.value) / max(1e-9, sum(float(w) for w in it.weights)),
            reverse=True
        )
        self.capacities = capacities
        self.best_val = Fraction(0)
        self.best_items = []
        self.n_dims = len(capacities)
        self.nodes_explored = 0

    def solve(self) -> Tuple[Fraction, List[ExactVectorItem]]:
        self._dfs(0, Fraction(0), [Fraction(0)] * self.n_dims, [])
        return self.best_val, self.best_items

    def _dfs(self, item_idx: int, current_val: Fraction, current_weights: List[Fraction], selected_items: List[ExactVectorItem]):
        self.nodes_explored += 1

        if item_idx == len(self.items):
            if current_val > self.best_val:
                self.best_val = current_val
                self.best_items = list(selected_items)
            return

        # Calculate fractional bound using remaining capacities and remaining items
        rem_caps = [self.capacities[j] - current_weights[j] for j in range(self.n_dims)]
        rem_items = self.items[item_idx:]

        frac_val, _, _ = solve_exact_fractional_vector_knapsack_opt(rem_items, rem_caps)
        upper_bound = current_val + frac_val

        if upper_bound <= self.best_val:
            return  # Prune

        # Branch 1: Include item (if it fits)
        item = self.items[item_idx]
        fits = True
        for j in range(self.n_dims):
            if current_weights[j] + item.weights[j] > self.capacities[j]:
                fits = False
                break

        if fits:
            new_weights = [current_weights[j] + item.weights[j] for j in range(self.n_dims)]
            selected_items.append(item)
            self._dfs(item_idx + 1, current_val + item.value, new_weights, selected_items)
            selected_items.pop()

        # Branch 2: Exclude item
        self._dfs(item_idx + 1, current_val, current_weights, selected_items)

def solve_exact_discrete_knapsack_bb(items: List[ExactVectorItem], capacities: List[Fraction]) -> Tuple[Fraction, List[ExactVectorItem]]:
    bb = ExactBranchAndBound(items, capacities)
    return bb.solve()
