"""
Baseline algorithms for online knapsack benchmarks.

Includes:
1. GreedyNoEviction: Classical online greedy packing without preemption.
2. IwamaTaketomiRemovable: Classical unaugmented removable knapsack (Iwama & Taketomi 2002).
3. StaticThreshold: Pure prediction-following thresholding without conservative guard.
4. FIFOEviction: Standard systems FIFO eviction buffer.
"""

from typing import List
import math

from src.models import Item, KnapsackState


class GreedyNoEviction:
    """Classical online greedy heuristic without eviction recourse."""

    def __init__(self, capacity: float = 1.0):
        """Init.
        
        Args:
            capacity (float):
        
        """
        self.capacity = capacity
        self.state = KnapsackState(capacity=capacity, items=[])

    def process_sequence(self, sequence: List[Item]) -> KnapsackState:
        """Worker function for sequence.
        
        Args:
            sequence:
        
        Returns:
            The computed result
        
        """
        for item in sequence:
            if self.state.current_weight + item.weight <= self.capacity:
                self.state.items.append(item)
        return self.state


class IwamaTaketomiRemovable:
    """
    Classical unaugmented removable knapsack algorithm (Iwama & Taketomi 2002).
    Evicts minimum-density items if incoming value satisfies v_new >= phi * v_evicted.
    """

    def __init__(self, capacity: float = 1.0, gamma: float = 0.0):
        """Init.
        
        Args:
            capacity (float):
            gamma (float):
        
        """
        self.capacity = capacity
        self.gamma = gamma
        self.phi = (1.0 + math.sqrt(5.0)) / 2.0
        self.state = KnapsackState(capacity=capacity, items=[], cumulative_penalty=0.0)

    def process_sequence(self, sequence: List[Item]) -> KnapsackState:
        """Worker function for sequence.
        
        Args:
            sequence:
        
        Returns:
            The computed result
        
        """
        for item in sequence:
            current_w = self.state.current_weight
            if current_w + item.weight <= self.capacity:
                self.state.items.append(item)
            else:
                overflow = (current_w + item.weight) - self.capacity
                sorted_candidates = sorted(self.state.items, key=lambda it: it.density)
                eviction_set = []
                eviction_w = 0.0
                eviction_v = 0.0
                for cand in sorted_candidates:
                    eviction_set.append(cand)
                    eviction_w += cand.weight
                    eviction_v += cand.value
                    if eviction_w >= overflow - 1e-12:
                        break

                if eviction_w >= overflow - 1e-12:
                    threshold = (self.phi + self.gamma) * eviction_v
                    if item.value >= threshold:
                        evicted_ids = {e.item_id for e in eviction_set}
                        self.state.items = [it for it in self.state.items if it.item_id not in evicted_ids]
                        self.state.items.append(item)
                        self.state.cumulative_penalty += self.gamma * eviction_v
        return self.state


class StaticThreshold:
    """
    Pure threshold heuristic using the ML prediction theta_hat.
    Accepts an item if rho >= theta_hat and space permits; evicts if incoming rho > lowest rho.
    Vulnerable to capacity collapse when theta_hat is severely miscalibrated.
    """

    def __init__(self, capacity: float = 1.0, predicted_theta: float = 1.0, gamma: float = 0.0):
        """Init.
        
        Args:
            capacity (float):
            predicted_theta (float):
            gamma (float):
        
        """
        self.capacity = capacity
        self.predicted_theta = predicted_theta
        self.gamma = gamma
        self.state = KnapsackState(capacity=capacity, items=[], cumulative_penalty=0.0)

    def process_sequence(self, sequence: List[Item]) -> KnapsackState:
        """Worker function for sequence.
        
        Args:
            sequence:
        
        Returns:
            The computed result
        
        """
        for item in sequence:
            if item.density < self.predicted_theta:
                continue

            current_w = self.state.current_weight
            if current_w + item.weight <= self.capacity:
                self.state.items.append(item)
            else:
                overflow = (current_w + item.weight) - self.capacity
                sorted_candidates = sorted(self.state.items, key=lambda it: it.density)
                eviction_set = []
                eviction_w = 0.0
                eviction_v = 0.0
                for cand in sorted_candidates:
                    eviction_set.append(cand)
                    eviction_w += cand.weight
                    eviction_v += cand.value
                    if eviction_w >= overflow - 1e-12:
                        break

                if eviction_w >= overflow - 1e-12 and item.value > (1.0 + self.gamma) * eviction_v:
                    evicted_ids = {e.item_id for e in eviction_set}
                    self.state.items = [it for it in self.state.items if it.item_id not in evicted_ids]
                    self.state.items.append(item)
                    self.state.cumulative_penalty += self.gamma * eviction_v
        return self.state


class FIFOEviction:
    """Standard systems FIFO buffer eviction policy."""

    def __init__(self, capacity: float = 1.0, gamma: float = 0.0):
        """Init.
        
        Args:
            capacity (float):
            gamma (float):
        
        """
        self.capacity = capacity
        self.gamma = gamma
        self.state = KnapsackState(capacity=capacity, items=[], cumulative_penalty=0.0)

    def process_sequence(self, sequence: List[Item]) -> KnapsackState:
        """Worker function for sequence.
        
        Args:
            sequence:
        
        Returns:
            The computed result
        
        """
        for item in sequence:
            while self.state.current_weight + item.weight > self.capacity and self.state.items:
                evicted = self.state.items.pop(0)  # Evict oldest item
                self.state.cumulative_penalty += self.gamma * evicted.value

            if self.state.current_weight + item.weight <= self.capacity:
                self.state.items.append(item)
        return self.state
