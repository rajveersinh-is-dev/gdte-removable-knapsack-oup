"""
Exact vector models using rational arithmetic to avoid floating-point issues in higher dimensions.
"""

from dataclasses import dataclass
from fractions import Fraction
from typing import List, Tuple
from src.exact_gdte import get_exact_mu


@dataclass(frozen=True)
class ExactVectorItem:
    item_id: int
    weights: List[Fraction]
    value: Fraction

    def scalarized_cost(self, dual_prices: List[Fraction]) -> Fraction:
        return sum((w * p for w, p in zip(self.weights, dual_prices)), start=Fraction(0))

    def scalarized_density(self, dual_prices: List[Fraction]) -> Fraction:
        cost = self.scalarized_cost(dual_prices)
        if cost <= Fraction(0):
            return Fraction(10**20)  # large number
        return self.value / cost


@dataclass
class ExactVectorKnapsackState:
    capacities: List[Fraction]
    items: List[ExactVectorItem]
    cumulative_penalty: Fraction = Fraction(0)

    @property
    def current_weights(self) -> List[Fraction]:
        n_dims = len(self.capacities)
        if not self.items:
            return [Fraction(0)] * n_dims

        w_sum = [Fraction(0)] * n_dims
        for item in self.items:
            for j in range(n_dims):
                w_sum[j] += item.weights[j]
        return w_sum

    @property
    def current_gross_value(self) -> Fraction:
        return sum((item.value for item in self.items), start=Fraction(0))

    @property
    def net_value(self) -> Fraction:
        return self.current_gross_value - self.cumulative_penalty

    def is_valid(self) -> bool:
        w_sum = self.current_weights
        for j in range(len(self.capacities)):
            if w_sum[j] > self.capacities[j]:
                return False
        return True
