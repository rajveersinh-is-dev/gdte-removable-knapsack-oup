"""
Exact Vector baselines for multidimensional knapsack using rational arithmetic.
"""

from typing import List
from fractions import Fraction
from src.vector_exact_models import ExactVectorItem, ExactVectorKnapsackState


class ExactVectorGreedyNoEviction:
    """Accepts items greedily if they fit, no eviction. Uses exact math."""
    def __init__(self, capacities: List[Fraction]):
        self.capacities = capacities
        self.state = ExactVectorKnapsackState(capacities=self.capacities.copy(), items=[], cumulative_penalty=Fraction(0))

    def process_item(self, item: ExactVectorItem) -> bool:
        fits = True
        curr_weights = self.state.current_weights
        for i in range(len(self.capacities)):
            if self.capacities[i] - curr_weights[i] < item.weights[i]:
                fits = False
                break
        if fits:
            self.state.items.append(item)
            return True
        return False

    def process_sequence(self, sequence: List[ExactVectorItem]) -> ExactVectorKnapsackState:
        for item in sequence:
            self.process_item(item)
        return self.state


class ExactVectorStaticThreshold:
    """Accepts items only if their scalarized density >= threshold, no eviction. Uses exact math."""
    def __init__(self, capacities: List[Fraction], dual_prices: List[Fraction], threshold: Fraction = Fraction(1)):
        self.capacities = capacities
        self.dual_prices = dual_prices
        self.threshold = threshold
        self.state = ExactVectorKnapsackState(capacities=self.capacities.copy(), items=[], cumulative_penalty=Fraction(0))

    def process_item(self, item: ExactVectorItem) -> bool:
        if item.scalarized_density(self.dual_prices) >= self.threshold:
            fits = True
            curr_weights = self.state.current_weights
            for i in range(len(self.capacities)):
                if self.capacities[i] - curr_weights[i] < item.weights[i]:
                    fits = False
                    break
            if fits:
                self.state.items.append(item)
                return True
        return False

    def process_sequence(self, sequence: List[ExactVectorItem]) -> ExactVectorKnapsackState:
        for item in sequence:
            self.process_item(item)
        return self.state
