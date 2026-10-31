"""
Multi-Dimensional Dantzig verification subsystem for non-exact bounding.

This module provides tools to calculate the independent 1D continuous Dantzig bound
for each dimension of a multi-dimensional knapsack problem and the overall
Multi-Dimensional Dantzig bound (the minimum of all 1D bounds).
It also verifies these bounds against the fractional Multi-Dimensional LP optimal.
"""

import numpy as np
from typing import List, Dict
from src.vector_models import VectorItem, solve_fractional_vector_knapsack_opt

def compute_1d_dantzig_bound(items: List[VectorItem], capacity: float, dim_index: int) -> float:
    """
    Computes the 1D continuous Dantzig bound for a specific dimension.

    Args:
        items: List of VectorItem instances.
        capacity: Available capacity in the specified dimension.
        dim_index: The index of the dimension to consider.

    Returns:
        The continuous Dantzig bound (float) for the specified dimension.
    """
    if capacity <= 0.0:
        return 0.0

    # Density function for the specific dimension
    def density(item: VectorItem) -> float:
        w = float(item.weights[dim_index])
        if w <= 0.0:
            return float('inf') if item.value > 0 else 0.0
        return float(item.value) / w

    sorted_items = sorted(items, key=density, reverse=True)

    bound = 0.0
    rem_cap = capacity

    for item in sorted_items:
        w = float(item.weights[dim_index])
        if w <= rem_cap:
            bound += item.value
            rem_cap -= w
        else:
            if w > 0.0:
                bound += item.value * (rem_cap / w)
            break

    return float(bound)

def compute_multidimensional_dantzig_bound(items: List[VectorItem], capacities: np.ndarray) -> float:
    """
    Computes the independent Multi-Dimensional Dantzig bound.
    The Multi-Dimensional Dantzig bound is defined as the minimum over all
    independent 1D continuous Dantzig bounds.

    Args:
        items: List of VectorItem instances.
        capacities: Numpy array of available capacities for all dimensions.

    Returns:
        The Multi-Dimensional continuous Dantzig bound.
    """
    if not items or len(capacities) == 0:
        return 0.0

    n_dims = len(capacities)
    min_bound = float('inf')

    for d in range(n_dims):
        d_bound = compute_1d_dantzig_bound(items, float(capacities[d]), d)
        if d_bound < min_bound:
            min_bound = d_bound

    return min_bound if min_bound != float('inf') else 0.0

def verify_dantzig_bounds(items: List[VectorItem], capacities: np.ndarray) -> Dict[str, float]:
    """
    Verifies that the Multi-Dimensional Dantzig bound is an upper bound to the
    fractional multi-dimensional LP optimum. The LP relaxation can be tighter
    than the Multi-Dimensional Dantzig bound because it considers all constraints
    simultaneously.

    Args:
        items: List of VectorItem instances.
        capacities: Numpy array of capacities.

    Returns:
        A dictionary containing:
        - dantzig_bound: The calculated multi-dimensional Dantzig bound.
        - lp_opt: The fractional multi-dimensional LP optimum.
        - is_valid: 1.0 if Dantzig bound >= lp_opt (within float tolerance), 0.0 otherwise.
        - gap: Difference between Dantzig bound and lp_opt.
    """
    dantzig_bound = compute_multidimensional_dantzig_bound(items, capacities)
    lp_opt, _, _ = solve_fractional_vector_knapsack_opt(items, capacities)

    # 1e-9 tolerance for floating-point arithmetic
    is_valid = float(dantzig_bound + 1e-9 >= lp_opt)
    gap = dantzig_bound - lp_opt

    return {
        "dantzig_bound": dantzig_bound,
        "lp_opt": lp_opt,
        "is_valid": is_valid,
        "gap": gap
    }
