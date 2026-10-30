"""
Exact rational arithmetic baselines for online knapsack algorithms.

This module provides exact versions of standard baselines using fractions.Fraction,
ensuring strict mathematical verification without float64 precision errors.
"""

from fractions import Fraction
from typing import List
from src.exact_models import ExactItem, ExactKnapsackState
import math

class ExactGreedyNoEviction:
    def __init__(self, capacity: Fraction = Fraction(1, 1)):
        self.capacity = capacity
        self.state = ExactKnapsackState(capacity=capacity, items=[])

    def process_item(self, item: ExactItem) -> bool:
        if self.state.current_weight + item.weight <= self.capacity:
            self.state.items.append(item)
            return True
        return False

    def process_sequence(self, sequence: List[ExactItem]) -> ExactKnapsackState:
        for item in sequence:
            self.process_item(item)
        return self.state


class ExactIwamaTaketomiRemovable:
    def __init__(self, capacity: Fraction = Fraction(1, 1), gamma: Fraction = Fraction(0, 1)):
        self.capacity = capacity
        self.gamma = gamma
        # exact phi approximation
        from decimal import Decimal, getcontext
        getcontext().prec = 100
        d_phi = (Decimal(1) + Decimal(5).sqrt()) / Decimal(2)
        self.phi = Fraction(d_phi).limit_denominator(10**30)
        self.state = ExactKnapsackState(capacity=capacity, items=[], cumulative_penalty=Fraction(0, 1))

    def process_item(self, item: ExactItem) -> bool:
        current_w = self.state.current_weight
        if current_w + item.weight <= self.capacity:
            self.state.items.append(item)
            return True
        else:
            overflow = (current_w + item.weight) - self.capacity
            sorted_candidates = sorted(self.state.items, key=lambda it: it.density)
            eviction_set = []
            eviction_w = Fraction(0)
            eviction_v = Fraction(0)
            for cand in sorted_candidates:
                eviction_set.append(cand)
                eviction_w += cand.weight
                eviction_v += cand.value
                if eviction_w >= overflow:
                    break

            if eviction_w >= overflow:
                threshold = (self.phi + self.gamma) * eviction_v
                if item.value >= threshold:
                    evicted_ids = {e.item_id for e in eviction_set}
                    self.state.items = [it for it in self.state.items if it.item_id not in evicted_ids]
                    self.state.items.append(item)
                    self.state.cumulative_penalty += self.gamma * eviction_v
                    return True
        return False

    def process_sequence(self, sequence: List[ExactItem]) -> ExactKnapsackState:
        for item in sequence:
            self.process_item(item)
        return self.state


class ExactStaticThreshold:
    def __init__(self, capacity: Fraction = Fraction(1, 1), predicted_theta: Fraction = Fraction(1, 1), gamma: Fraction = Fraction(0, 1)):
        self.capacity = capacity
        self.predicted_theta = predicted_theta
        self.gamma = gamma
        self.state = ExactKnapsackState(capacity=capacity, items=[], cumulative_penalty=Fraction(0, 1))

    def process_item(self, item: ExactItem) -> bool:
        if item.density < self.predicted_theta:
            return False

        current_w = self.state.current_weight
        if current_w + item.weight <= self.capacity:
            self.state.items.append(item)
            return True
        else:
            overflow = (current_w + item.weight) - self.capacity
            sorted_candidates = sorted(self.state.items, key=lambda it: it.density)
            eviction_set = []
            eviction_w = Fraction(0)
            eviction_v = Fraction(0)
            for cand in sorted_candidates:
                eviction_set.append(cand)
                eviction_w += cand.weight
                eviction_v += cand.value
                if eviction_w >= overflow:
                    break

            if eviction_w >= overflow and item.value > (Fraction(1) + self.gamma) * eviction_v:
                evicted_ids = {e.item_id for e in eviction_set}
                self.state.items = [it for it in self.state.items if it.item_id not in evicted_ids]
                self.state.items.append(item)
                self.state.cumulative_penalty += self.gamma * eviction_v
                return True
        return False

    def process_sequence(self, sequence: List[ExactItem]) -> ExactKnapsackState:
        for item in sequence:
            self.process_item(item)
        return self.state


class ExactFIFOEviction:
    def __init__(self, capacity: Fraction = Fraction(1, 1), gamma: Fraction = Fraction(0, 1)):
        self.capacity = capacity
        self.gamma = gamma
        self.state = ExactKnapsackState(capacity=capacity, items=[], cumulative_penalty=Fraction(0, 1))

    def process_item(self, item: ExactItem) -> bool:
        while self.state.current_weight + item.weight > self.capacity and self.state.items:
            evicted = self.state.items.pop(0)
            self.state.cumulative_penalty += self.gamma * evicted.value

        if self.state.current_weight + item.weight <= self.capacity:
            self.state.items.append(item)
            return True
        return False

    def process_sequence(self, sequence: List[ExactItem]) -> ExactKnapsackState:
        for item in sequence:
            self.process_item(item)
        return self.state
