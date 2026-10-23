"""
Exact Vector GDTE using rational arithmetic.
"""

from fractions import Fraction
from typing import List
from src.vector_exact_models import ExactVectorItem, ExactVectorKnapsackState
from src.exact_gdte import get_exact_mu


class ExactVectorGuardedDualThresholdEviction:
    def __init__(
        self,
        capacities: List[Fraction],
        predicted_dual_prices: List[Fraction],
        gamma: Fraction = Fraction(0),
        alpha: Fraction = Fraction(9, 10)
    ):
        self.capacities = capacities
        self.predicted_dual_prices = predicted_dual_prices
        self.gamma = gamma
        self.alpha = alpha
        self.mu = get_exact_mu(gamma)

        self.state = ExactVectorKnapsackState(
            capacities=list(self.capacities),
            items=[],
            cumulative_penalty=Fraction(0)
        )

    def _is_core(self, item: ExactVectorItem) -> bool:
        return item.scalarized_density(self.predicted_dual_prices) >= self.alpha

    def process_sequence(self, sequence: List[ExactVectorItem]) -> ExactVectorKnapsackState:
        for item in sequence:
            self._handle_arrival(item)
        return self.state

    def _handle_arrival(self, arriving_item: ExactVectorItem):
        n_dims = len(self.capacities)

        # Check absolute fit
        for j in range(n_dims):
            if arriving_item.weights[j] > self.capacities[j]:
                return

        # Check immediate fit
        curr_w = self.state.current_weights
        fits = True
        for j in range(n_dims):
            if curr_w[j] + arriving_item.weights[j] > self.capacities[j]:
                fits = False
                break

        if fits:
            self.state.items.append(arriving_item)
            return

        # Eviction logic
        current_items_sorted = sorted(
            self.state.items,
            key=lambda it: it.scalarized_density(self.predicted_dual_prices)
        )

        eviction_set = []
        eviction_set_weights = [Fraction(0)] * n_dims
        eviction_set_value = Fraction(0)
        can_fit = False

        for it in current_items_sorted:
            eviction_set.append(it)
            for j in range(n_dims):
                eviction_set_weights[j] += it.weights[j]
            eviction_set_value += it.value

            # check fit
            f = True
            for j in range(n_dims):
                rem = self.capacities[j] - curr_w[j]
                if rem + eviction_set_weights[j] < arriving_item.weights[j]:
                    f = False
                    break
            if f:
                can_fit = True
                break

        if not can_fit:
            return

        is_arriving_core = self._is_core(arriving_item)
        all_fallback = all(not self._is_core(it) for it in eviction_set)

        can_evict = False
        if is_arriving_core and all_fallback:
            if arriving_item.value >= (Fraction(1) + self.gamma) * eviction_set_value:
                can_evict = True
        else:
            if arriving_item.value >= (self.mu + self.gamma) * eviction_set_value:
                can_evict = True

        if can_evict:
            for it in eviction_set:
                self.state.items.remove(it)
            self.state.items.append(arriving_item)
            self.state.cumulative_penalty += self.gamma * eviction_set_value
