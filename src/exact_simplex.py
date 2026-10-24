"""
Exact Rational Simplex Algorithm using Python's fractions.Fraction.

This module provides a robust, arbitrary-precision implementation of the
Two-Phase Simplex method, necessary for exact verification of fractional
solutions and dual prices (shadow prices) in multidimensional problems
where float64 rounding errors would otherwise compromise the mathematical proofs.
"""

from fractions import Fraction
from typing import List, Tuple, Optional
import copy


def pivot(tableau: List[List[Fraction]], row: int, col: int) -> None:
    """Performs a single pivot operation on the given tableau."""
    num_rows = len(tableau)
    num_cols = len(tableau[0])

    pivot_val = tableau[row][col]

    # Normalize pivot row
    for j in range(num_cols):
        tableau[row][j] = tableau[row][j] / pivot_val

    # Eliminate other rows
    for i in range(num_rows):
        if i != row:
            factor = tableau[i][col]
            for j in range(num_cols):
                tableau[i][j] -= factor * tableau[row][j]


def phase_one(tableau: List[List[Fraction]], basic_vars: List[int], num_artificial: int, num_original_vars: int) -> bool:
    """Executes Phase I of the Two-Phase Simplex method."""
    num_rows = len(tableau)
    num_cols = len(tableau[0])

    while True:
        # Check optimality for Phase I (minimize artificials => max -sum(artificials))
        # Phase I objective is in row 0
        min_obj_coef = Fraction(0)
        entering_col = -1

        for j in range(num_cols - 1): # Exclude RHS
            if tableau[0][j] < min_obj_coef:
                min_obj_coef = tableau[0][j]
                entering_col = j

        if entering_col == -1:
            break # Optimal for Phase I

        # Ratio test
        min_ratio = None
        leaving_row = -1

        for i in range(2, num_rows): # Rows 0 and 1 are objectives
            if tableau[i][entering_col] > 0:
                ratio = tableau[i][-1] / tableau[i][entering_col]
                if min_ratio is None or ratio < min_ratio:
                    min_ratio = ratio
                    leaving_row = i

        if leaving_row == -1:
            return False # Unbounded, shouldn't happen in Phase I if formulated correctly

        # Pivot
        pivot(tableau, leaving_row, entering_col)
        basic_vars[leaving_row - 2] = entering_col

    # Check if feasible
    if tableau[0][-1] < 0: # Artificial objective < 0 means infeasible
        # Allow small numerical error handling? No, this is exact arithmetic.
        if tableau[0][-1] != Fraction(0):
            return False

    return True


def phase_two(tableau: List[List[Fraction]], basic_vars: List[int]) -> bool:
    """Executes Phase II of the Two-Phase Simplex method."""
    num_rows = len(tableau)
    num_cols = len(tableau[0])

    while True:
        # Check optimality for Phase II
        # Phase II objective is in row 1
        min_obj_coef = Fraction(0)
        entering_col = -1

        for j in range(num_cols - 1): # Exclude RHS
            if tableau[1][j] < min_obj_coef:
                min_obj_coef = tableau[1][j]
                entering_col = j

        if entering_col == -1:
            break # Optimal

        # Ratio test
        min_ratio = None
        leaving_row = -1

        for i in range(2, num_rows):
            if tableau[i][entering_col] > 0:
                ratio = tableau[i][-1] / tableau[i][entering_col]
                if min_ratio is None or ratio < min_ratio:
                    min_ratio = ratio
                    leaving_row = i

        if leaving_row == -1:
            return False # Unbounded

        # Pivot
        pivot(tableau, leaving_row, entering_col)
        basic_vars[leaving_row - 2] = entering_col

    return True


def solve_lp_exact(
    c: List[Fraction],
    A_ub: List[List[Fraction]],
    b_ub: List[Fraction]
) -> Tuple[Optional[List[Fraction]], Optional[Fraction], Optional[List[Fraction]]]:
    """
    Solves max c^T x subject to A_ub x <= b_ub, x >= 0 using Exact Two-Phase Simplex.

    Args:
        c: Objective coefficients (to MAXIMIZE).
        A_ub: Constraint matrix (<=).
        b_ub: Constraint right-hand sides.

    Returns:
        A tuple (x, max_val, dual_prices) or (None, None, None) if infeasible/unbounded.
    """
    if not c or not A_ub or not b_ub:
        return None, None, None

    num_vars = len(c)
    num_constraints = len(b_ub)

    # We will formulate it as a standard form problem:
    # Maximize z = c^T x
    # Subject to A_ub x + s = b_ub
    # x, s >= 0
    #
    # Note: b_ub must be non-negative for this straightforward initialization.
    # If any b_i < 0, we'd multiply by -1 and introduce an artificial variable.

    num_slacks = num_constraints
    num_artificials = sum(1 for b in b_ub if b < 0)

    total_vars = num_vars + num_slacks + num_artificials
    total_cols = total_vars + 1 # +1 for RHS

    # Tableau structure:
    # Row 0: Artificial Objective (Phase I)
    # Row 1: Original Objective (Phase II)
    # Rows 2..N+1: Constraints

    tableau = [[Fraction(0) for _ in range(total_cols)] for _ in range(num_constraints + 2)]

    # Setup Original Objective (maximize c^T x -> Phase II obj row = -c^T x + z = 0)
    for j in range(num_vars):
        tableau[1][j] = -c[j]

    # Setup Constraints
    slack_idx = num_vars
    art_idx = num_vars + num_slacks

    basic_vars = [-1 for _ in range(num_constraints)]

    for i in range(num_constraints):
        row = i + 2
        for j in range(num_vars):
            tableau[row][j] = A_ub[i][j]

        b_val = b_ub[i]

        if b_val >= 0:
            # Slack variable forms initial basis
            tableau[row][slack_idx] = Fraction(1)
            tableau[row][-1] = b_val
            basic_vars[i] = slack_idx
            slack_idx += 1
        else:
            # Need artificial variable
            tableau[row][slack_idx] = Fraction(-1) # surplus
            tableau[row][art_idx] = Fraction(1)    # artificial
            tableau[row][-1] = -b_val
            for j in range(num_vars):
                tableau[row][j] = -tableau[row][j]

            # Phase I objective: minimize sum of artificials -> maximize -sum(A)
            # Row 0 starts as 0. We want to substitute the artificials out of row 0.
            # Row 0 = Row 0 - Row i (to eliminate A_i from basis in obj)
            for j in range(total_cols):
                tableau[0][j] -= tableau[row][j]

            tableau[0][art_idx] = Fraction(0) # Artificial column should have 0 in phase I obj row after substitution

            basic_vars[i] = art_idx
            slack_idx += 1
            art_idx += 1

    # Run Phase I if we have artificial variables
    if num_artificials > 0:
        is_feasible = phase_one(tableau, basic_vars, num_artificials, num_vars + num_slacks)
        if not is_feasible:
            return None, None, None

    # Run Phase II
    # We can effectively ignore artificial columns now
    is_bounded = phase_two(tableau, basic_vars)
    if not is_bounded:
        return None, None, None

    # Extract solution
    x = [Fraction(0) for _ in range(num_vars)]
    for i in range(num_constraints):
        bv = basic_vars[i]
        if bv < num_vars:
            x[bv] = tableau[i+2][-1]

    max_val = tableau[1][-1]

    # Extract dual prices (shadow prices)
    # They correspond to the reduced costs of the slack variables in the optimal tableau
    dual_prices = [Fraction(0) for _ in range(num_constraints)]
    slack_start = num_vars
    for i in range(num_constraints):
        # Slack for constraint i is at index slack_start + i
        dual_prices[i] = tableau[1][slack_start + i]

    return x, max_val, dual_prices
