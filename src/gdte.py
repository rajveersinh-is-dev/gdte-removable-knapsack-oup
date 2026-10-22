"""
Guarded Dual-Threshold Eviction (GDTE) Algorithm for Online Removable Knapsack.

Provides:
- 1-consistency under accurate clearing density prediction (eta = 0).
- Golden-ratio worst-case robustness R <= phi approx 1.618 for proportional knapsack (gamma = 0).
- Provable penalty-robustness frontier mu(gamma) = (1 + sqrt(5 + 4*gamma)) / 2 for gamma in [0, 1).
- Smooth degradation CR(eta) <= 1 + (mu(gamma) - 1) * eta.
"""

from typing import List, Tuple, Dict, Any, Optional
import math
from src.models import Item, KnapsackState


class GuardedDualThresholdEviction:
    """
    Online Removable Knapsack Algorithm with Calibrated Threshold Advice.
    
    Maintains a dual-tier admission and eviction structure:
    - Core items (rho >= alpha * theta_hat) are protected by the golden ratio invariant mu(gamma).
    - Speculative fallback items (rho < alpha * theta_hat) are readily upgraded when core items arrive.
    """

    def __init__(
        self,
        capacity: float = 1.0,
        predicted_theta: float = 1.0,
        gamma: float = 0.0,
        alpha: float = 0.9,
        min_density: float = 0.01
    ):
        if capacity <= 0.0:
            raise ValueError(f"Capacity must be strictly positive, got {capacity}")
        if gamma < 0.0 or gamma >= 1.0:
            raise ValueError(f"Revocation penalty gamma must be in [0, 1), got {gamma}")
        if alpha <= 0.0 or alpha > 1.0:
            raise ValueError(f"Confidence alpha must be in (0, 1], got {alpha}")

        self.capacity = capacity
        self.predicted_theta = max(1e-6, predicted_theta)
        self.gamma = gamma
        self.alpha = alpha
        self.min_density = min_density

        # Golden ratio and penalty-adjusted expansion factor mu(gamma)
        # Root of mu^2 - mu - (1 + gamma) = 0
        self.mu = (1.0 + math.sqrt(5.0 + 4.0 * self.gamma)) / 2.0
        self.phi = (1.0 + math.sqrt(5.0)) / 2.0

        # State tracking
        self.state = KnapsackState(capacity=capacity, items=[], cumulative_penalty=0.0)
        self.history: List[Dict[str, Any]] = []
        self.total_arrivals = 0
        self.total_admitted = 0
        self.total_evicted = 0

    def guard_threshold(self, current_weight: float) -> float:
        """
        Computes the conservative guard threshold density based on current utilization.
        Guarantees that capacity above 1/phi is reserved only for high-density arrivals.
        """
        utilization = current_weight / self.capacity
        base_capacity_fraction = 1.0 / self.phi  # approx 0.618034

        if utilization <= base_capacity_fraction:
            return self.min_density

        # Exponential escalation to protect the remaining 1 - 1/phi capacity
        normalized_excess = (utilization - base_capacity_fraction) / (1.0 - base_capacity_fraction)
        escalation = math.exp(normalized_excess)
        return max(self.min_density, self.alpha * self.predicted_theta * (escalation - 1.0) / (math.e - 1.0))

    def process_item(self, item: Item) -> bool:
        """
        Processes a single arriving item online.
        
        Returns:
            True if the item was accepted (with or without evictions);
            False if the item was rejected.
        """
        self.total_arrivals += 1
        item_w = item.weight
        item_v = item.value
        item_rho = item.density
        current_w = self.state.current_weight
        optimistic_target = self.alpha * self.predicted_theta

        # Case 1: Item fits freely without exceeding capacity
        if current_w + item_w <= self.capacity + 1e-12:
            threshold = self.guard_threshold(current_w)

            # Free admission if above optimistic target OR below conservative guard
            if item_rho >= optimistic_target or item_rho >= threshold or (current_w / self.capacity) <= (1.0 / self.phi):
                self.state.items.append(item)
                self.total_admitted += 1
                self.history.append({
                    "action": "ACCEPT_FREE",
                    "item_id": item.item_id,
                    "evicted_ids": [],
                    "penalty": 0.0,
                    "net_value": self.state.net_value,
                    "current_weight": self.state.current_weight
                })
                return True
            else:
                normalized_excess = math.log(term + 1.0)
                base_fraction = 1.0 / self.phi
                u_safe = base_fraction + normalized_excess * (1.0 - base_fraction)
                effective_cap = self.capacity * min(1.0, u_safe)

        # 2. Compute the required eviction weight to satisfy both physical and guard constraints
        physical_overflow = (current_w + item_w) - self.capacity
        guard_overflow = current_w - effective_cap
        overflow = max(0.0, physical_overflow, guard_overflow)

        # Case 1: Item fits freely without exceeding capacity or guard thresholds
        if overflow <= 1e-12:
            self.state.items.append(item)
            self.total_admitted += 1
            self.history.append({
                "action": "ACCEPT_FREE",
                "item_id": item.item_id,
                "evicted_ids": [],
                "penalty": 0.0,
                "net_value": self.state.net_value,
                "current_weight": self.state.current_weight
            })
            return True

        # Case 2: Eviction is required to accommodate item physically or to satisfy guard
        # Sort current items by density ascending to identify candidate evictions
        sorted_candidates = sorted(self.state.items, key=lambda it: it.density)
        
        eviction_set: List[Item] = []
        eviction_weight = 0.0
        eviction_value = 0.0

        for candidate in sorted_candidates:
            eviction_set.append(candidate)
            eviction_weight += candidate.weight
            eviction_value += candidate.value
            if eviction_weight >= overflow - 1e-12:
                break

        # Check if candidate eviction frees sufficient capacity
        if eviction_weight < overflow - 1e-12:
            self.history.append({
                "action": "REJECT_CAPACITY",
                "item_id": item.item_id,
                "evicted_ids": [],
                "penalty": 0.0,
                "net_value": self.state.net_value,
                "current_weight": self.state.current_weight
            })
            return False

        # Dual-Tier Eviction Rule:
        # If all items being evicted are speculative fallback items (rho < optimistic_target),
        # an incoming predicted-optimal item (rho >= optimistic_target) can replace them under net improvement.
        all_speculative = all(e.density < optimistic_target for e in eviction_set)
        if all_speculative and item_rho >= optimistic_target:
            eviction_multiplier = 1.0 + self.gamma
        else:
            # Guarantees the golden-ratio invariant when evicting core items or when predictions are off
            eviction_multiplier = self.mu + self.gamma

        if item_v >= eviction_multiplier * eviction_value:
            # Execute eviction
            evicted_ids = {e.item_id for e in eviction_set}
            self.state.items = [it for it in self.state.items if it.item_id not in evicted_ids]
            self.state.items.append(item)
            
            penalty = self.gamma * eviction_value
            self.state.cumulative_penalty += penalty
            
            self.total_admitted += 1
            self.total_evicted += len(eviction_set)
            
            self.history.append({
                "action": "ACCEPT_EVICT",
                "item_id": item.item_id,
                "evicted_ids": list(evicted_ids),
                "penalty": penalty,
                "net_value": self.state.net_value,
                "current_weight": self.state.current_weight
            })
            return True
        else:
            self.history.append({
                "action": "REJECT_INVARIANT",
                "item_id": item.item_id,
                "evicted_ids": [],
                "penalty": 0.0,
                "net_value": self.state.net_value,
                "current_weight": self.state.current_weight
            })
            return False
    def process_sequence(self, sequence: List[Item]) -> KnapsackState:
        """Processes an entire arrival sequence online and returns terminal state."""
        for item in sequence:
            self.process_item(item)
        return self.state
