"""
Metamorphic Engine for MDP subsystem.

Formalizes properties that must hold mathematically irrespective of specific sequence values.
Applies transformations to MDP inputs and asserts corresponding invariants on the optimal expected bounds.
"""

from fractions import Fraction
from typing import List, Dict, Callable
from src.exact_models import ExactItem
from src.vector_exact_models import ExactVectorItem
from src.exact_mdp_scalar import ScalarKnapsackMDP, AugmentedScalarState
from src.exact_mdp_vector import VectorKnapsackMDP, AugmentedVectorState
from src.exact_mdp_core import BackwardInductionEngine

class MDPMetamorphicVerifier:
    def __init__(self):
        pass

    def verify_reward_scaling(
        self,
        capacity: Fraction,
        gamma: Fraction,
        base_distributions: List[Dict[ExactItem, Fraction]],
        scale_factor: Fraction
    ) -> bool:
        """
        If all item values are multiplied by k > 0, the expected optimal value
        should multiply by exactly k.
        """
        # Base MDP
        mdp_base = ScalarKnapsackMDP(capacity, base_distributions, gamma)
        engine_base = BackwardInductionEngine(mdp_base, mdp_base.horizon)
        init_item = list(base_distributions[0].keys())[0] if base_distributions and base_distributions[0] else None
        init_state = AugmentedScalarState((), init_item)
        engine_base.solve([init_state])
        base_val = engine_base.get_optimal_value(init_state)

        # Scaled MDP
        scaled_distributions = []
        for dist in base_distributions:
            scaled_dist = {}
            for item, prob in dist.items():
                scaled_item = ExactItem(item.item_id, item.weight, item.value * scale_factor)
                scaled_dist[scaled_item] = prob
            scaled_distributions.append(scaled_dist)

        mdp_scaled = ScalarKnapsackMDP(capacity, scaled_distributions, gamma)
        engine_scaled = BackwardInductionEngine(mdp_scaled, mdp_scaled.horizon)

        init_scaled_item = list(scaled_distributions[0].keys())[0] if scaled_distributions and scaled_distributions[0] else None
        init_state_scaled = AugmentedScalarState((), init_scaled_item)
        engine_scaled.solve([init_state_scaled])
        scaled_val = engine_scaled.get_optimal_value(init_state_scaled)

        return scaled_val == base_val * scale_factor

    def verify_capacity_scaling(
        self,
        capacity: Fraction,
        gamma: Fraction,
        base_distributions: List[Dict[ExactItem, Fraction]],
        scale_factor: Fraction
    ) -> bool:
        """
        If capacity and all item weights are multiplied by k > 0, the expected
        optimal value should be completely invariant.
        """
        # Base MDP
        mdp_base = ScalarKnapsackMDP(capacity, base_distributions, gamma)
        engine_base = BackwardInductionEngine(mdp_base, mdp_base.horizon)
        init_item = list(base_distributions[0].keys())[0] if base_distributions and base_distributions[0] else None
        init_state = AugmentedScalarState((), init_item)
        engine_base.solve([init_state])
        base_val = engine_base.get_optimal_value(init_state)

        # Scaled MDP
        scaled_capacity = capacity * scale_factor
        scaled_distributions = []
        for dist in base_distributions:
            scaled_dist = {}
            for item, prob in dist.items():
                scaled_item = ExactItem(item.item_id, item.weight * scale_factor, item.value)
                scaled_dist[scaled_item] = prob
            scaled_distributions.append(scaled_dist)

        mdp_scaled = ScalarKnapsackMDP(scaled_capacity, scaled_distributions, gamma)
        engine_scaled = BackwardInductionEngine(mdp_scaled, mdp_scaled.horizon)

        init_scaled_item = list(scaled_distributions[0].keys())[0] if scaled_distributions and scaled_distributions[0] else None
        init_state_scaled = AugmentedScalarState((), init_scaled_item)
        engine_scaled.solve([init_state_scaled])
        scaled_val = engine_scaled.get_optimal_value(init_state_scaled)

        return scaled_val == base_val

    def verify_probability_splitting(
        self,
        capacity: Fraction,
        gamma: Fraction,
        base_distributions: List[Dict[ExactItem, Fraction]]
    ) -> bool:
        """
        If a discrete probability mass `p` for an item is split into two identical
        clones of the item with probability `p/2`, the expected value must remain invariant.
        """
        # Base MDP
        mdp_base = ScalarKnapsackMDP(capacity, base_distributions, gamma)
        engine_base = BackwardInductionEngine(mdp_base, mdp_base.horizon)
        init_item = list(base_distributions[0].keys())[0] if base_distributions and base_distributions[0] else None
        init_state = AugmentedScalarState((), init_item)
        engine_base.solve([init_state])
        base_val = engine_base.get_optimal_value(init_state)

        # Split distributions
        split_distributions = []
        for step, dist in enumerate(base_distributions):
            split_dist = {}
            for item, prob in dist.items():
                # For step 0, since it defines the initial state, we don't split to keep the init state unambiguous
                if step == 0 or prob <= Fraction(0):
                    split_dist[item] = prob
                else:
                    # Create two identical clones (different IDs so they don't map to same dict key)
                    clone_1 = ExactItem(item.item_id * 1000 + 1, item.weight, item.value)
                    clone_2 = ExactItem(item.item_id * 1000 + 2, item.weight, item.value)
                    split_dist[clone_1] = prob / Fraction(2)
                    split_dist[clone_2] = prob / Fraction(2)
            split_distributions.append(split_dist)

        mdp_split = ScalarKnapsackMDP(capacity, split_distributions, gamma)
        engine_split = BackwardInductionEngine(mdp_split, mdp_split.horizon)

        init_split_item = list(split_distributions[0].keys())[0] if split_distributions and split_distributions[0] else None
        init_state_split = AugmentedScalarState((), init_split_item)
        engine_split.solve([init_state_split])
        split_val = engine_split.get_optimal_value(init_state_split)

        return split_val == base_val

    def verify_dimension_permutation(
        self,
        capacities: List[Fraction],
        gamma: Fraction,
        base_distributions: List[Dict[ExactVectorItem, Fraction]],
        permutation: List[int]
    ) -> bool:
        """
        If dimensions are permuted across capacities and all items identically,
        the expected value remains invariant.
        """
        n_dims = len(capacities)
        if len(permutation) != n_dims or set(permutation) != set(range(n_dims)):
            raise ValueError("Invalid permutation")

        # Base Vector MDP
        mdp_base = VectorKnapsackMDP(capacities, base_distributions, gamma)
        engine_base = BackwardInductionEngine(mdp_base, mdp_base.horizon)
        init_item = list(base_distributions[0].keys())[0] if base_distributions and base_distributions[0] else None
        init_state = AugmentedVectorState((), init_item)
        engine_base.solve([init_state])
        base_val = engine_base.get_optimal_value(init_state)

        # Permuted Vector MDP
        permuted_capacities = [capacities[i] for i in permutation]

        permuted_distributions = []
        for dist in base_distributions:
            perm_dist = {}
            for item, prob in dist.items():
                permuted_weights = tuple(item.weights[i] for i in permutation)
                permuted_item = ExactVectorItem(item.item_id, permuted_weights, item.value)
                perm_dist[permuted_item] = prob
            permuted_distributions.append(perm_dist)

        mdp_perm = VectorKnapsackMDP(permuted_capacities, permuted_distributions, gamma)
        engine_perm = BackwardInductionEngine(mdp_perm, mdp_perm.horizon)

        init_perm_item = list(permuted_distributions[0].keys())[0] if permuted_distributions and permuted_distributions[0] else None
        init_state_perm = AugmentedVectorState((), init_perm_item)
        engine_perm.solve([init_state_perm])
        perm_val = engine_perm.get_optimal_value(init_state_perm)

        return perm_val == base_val
