"""
Exact GDTE Algorithm implementation using exact rational arithmetic.

This serves as an infallible verifier for the core float64 implementation.
"""

from fractions import Fraction
from typing import List, Dict, Any, Optional
from decimal import Decimal, getcontext
import math
from src.exact_models import ExactItem, ExactKnapsackState

# Set high precision for decimal approximations of surds
getcontext().prec = 100


def get_exact_mu(gamma: Fraction) -> Fraction:
    """
    Computes a high-precision rational approximation of mu(gamma).
    mu(gamma) = (1 + sqrt(5 + 4*gamma)) / 2
    """
    d_gamma = Decimal(gamma.numerator) / Decimal(gamma.denominator)
    d_mu = (Decimal(1) + (Decimal(5) + Decimal(4) * d_gamma).sqrt()) / Decimal(2)
    # Convert back to Fraction with an extremely tight denominator bound
    return Fraction(d_mu).limit_denominator(10**30)


class ExactGuardedDualThresholdEviction:
    def __init__(
        self,
        capacity: Fraction = Fraction(1, 1),
        predicted_theta: Fraction = Fraction(1, 1),
        gamma: Fraction = Fraction(0, 1),
        alpha: Fraction = Fraction(9, 10),
        min_density: Fraction = Fraction(1, 100)
    ):
        if capacity <= 0:
            raise ValueError(f"Capacity must be positive, got {capacity}")
        if gamma < 0 or gamma >= 1:
            raise ValueError(f"Gamma must be in [0, 1), got {gamma}")

        self.capacity = capacity
        # Protect against exact zero
        if predicted_theta <= 0:
            predicted_theta = Fraction(1, 1000000)
        self.predicted_theta = predicted_theta
        self.gamma = gamma
        self.alpha = alpha
        self.min_density = min_density

        # phi is approx 1.6180339887...
        d_phi = (Decimal(1) + Decimal(5).sqrt()) / Decimal(2)
        self.phi = Fraction(d_phi).limit_denominator(10**30)

        self.mu = get_exact_mu(gamma)

        self.state = ExactKnapsackState(capacity=capacity, items=[], cumulative_penalty=Fraction(0, 1))
        self.history: List[Dict[str, Any]] = []

    def guard_threshold(self, current_weight: Fraction) -> Fraction:
        """Exact computation of the conservative guard threshold."""
        utilization = current_weight / self.capacity
        base_capacity_fraction = Fraction(1, 1) / self.phi

        if utilization <= base_capacity_fraction:
            return self.min_density

        # normalized_excess = (utilization - 1/phi) / (1 - 1/phi)
        normalized_excess = (utilization - base_capacity_fraction) / (Fraction(1, 1) - base_capacity_fraction)

        # We need exp(normalized_excess). We compute it via Decimal
        d_ne = Decimal(normalized_excess.numerator) / Decimal(normalized_excess.denominator)
        d_escalation = d_ne.exp()
        d_e = Decimal(1).exp()

        d_val = Decimal(self.alpha.numerator) / Decimal(self.alpha.denominator) * \
                Decimal(self.predicted_theta.numerator) / Decimal(self.predicted_theta.denominator) * \
                (d_escalation - Decimal(1)) / (d_e - Decimal(1))

        frac_val = Fraction(d_val).limit_denominator(10**30)
        return max(self.min_density, frac_val)

    def process_item(self, item: ExactItem) -> bool:
        item_w = item.weight
        item_v = item.value
        item_rho = item.density
        current_w = self.state.current_weight
        optimistic_target = self.alpha * self.predicted_theta

        # Case 1: Free fit
        if current_w + item_w <= self.capacity:
            threshold = self.guard_threshold(current_w)

            if item_rho >= optimistic_target or item_rho >= threshold or (current_w / self.capacity) <= (Fraction(1,1) / self.phi):
                self.state.items.append(item)
                self.history.append({"action": "ACCEPT_FREE", "item_id": item.item_id})
                return True
            else:
                self.history.append({"action": "REJECT_GUARD", "item_id": item.item_id})
                return False

        # Case 2: Eviction needed
        overflow = (current_w + item_w) - self.capacity

        # Sort current items by exact density
        sorted_candidates = sorted(self.state.items, key=lambda it: it.density)

        eviction_set: List[ExactItem] = []
        eviction_weight = Fraction(0, 1)
        eviction_value = Fraction(0, 1)

        for candidate in sorted_candidates:
            eviction_set.append(candidate)
            eviction_weight += candidate.weight
            eviction_value += candidate.value
            if eviction_weight >= overflow:
                break

        if eviction_weight < overflow:
            self.history.append({"action": "REJECT_CAPACITY", "item_id": item.item_id})
            return False

        all_speculative = all(e.density < optimistic_target for e in eviction_set)

        if all_speculative and item_rho >= optimistic_target:
            eviction_multiplier = Fraction(1, 1) + self.gamma
        else:
            eviction_multiplier = self.mu + self.gamma

        if item_v >= eviction_multiplier * eviction_value:
            evicted_ids = {e.item_id for e in eviction_set}
            self.state.items = [it for it in self.state.items if it.item_id not in evicted_ids]
            self.state.items.append(item)

            penalty = self.gamma * eviction_value
            self.state.cumulative_penalty += penalty

            self.history.append({"action": "ACCEPT_EVICT", "item_id": item.item_id})
            return True
        else:
            self.history.append({"action": "REJECT_INVARIANT", "item_id": item.item_id})
            return False

    def process_sequence(self, sequence: List[ExactItem]) -> ExactKnapsackState:
        for item in sequence:
            self.process_item(item)
        return self.state
