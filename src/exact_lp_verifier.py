"""
Mathematical LP Verification Framework.

This module provides an ExactLPVerifier class to independently and mathematically
verify the exact rational outputs from `solve_lp_exact` (primal and dual solutions).
It ensures properties such as Primal Feasibility, Dual Feasibility, Weak Duality,
Strong Duality, and Complementary Slackness strictly using fractions.Fraction.
"""

from fractions import Fraction
from typing import List

class ExactLPVerifier:
    def __init__(
        self,
        c: List[Fraction],
        A_ub: List[List[Fraction]],
        b_ub: List[Fraction],
        x: List[Fraction],
        max_val: Fraction,
        duals: List[Fraction]
    ):
        self.c = c
        self.A_ub = A_ub
        self.b_ub = b_ub
        self.x = x
        self.max_val = max_val
        self.duals = duals
        self.num_vars = len(c)
        self.num_constraints = len(b_ub)

    def verify_primal_feasibility(self) -> bool:
        """Verifies A_ub * x <= b_ub and x >= 0."""
        if not self.x:
            return False

        # x >= 0
        for xi in self.x:
            if xi < Fraction(0):
                return False

        # A_ub * x <= b_ub
        for i in range(self.num_constraints):
            row_sum = sum(self.A_ub[i][j] * self.x[j] for j in range(self.num_vars))
            if row_sum > self.b_ub[i]:
                return False

        return True

    def verify_dual_feasibility(self) -> bool:
        """Verifies A_ub^T * y >= c and y >= 0."""
        if not self.duals:
            return False

        # y >= 0
        for yi in self.duals:
            if yi < Fraction(0):
                return False

        # A_ub^T * y >= c
        for j in range(self.num_vars):
            col_sum = sum(self.A_ub[i][j] * self.duals[i] for i in range(self.num_constraints))
            if col_sum < self.c[j]:
                return False

        return True

    def verify_weak_duality(self) -> bool:
        """Verifies c^T x <= b_ub^T y."""
        if not self.x or not self.duals:
            return False

        primal_obj = sum(self.c[j] * self.x[j] for j in range(self.num_vars))
        dual_obj = sum(self.b_ub[i] * self.duals[i] for i in range(self.num_constraints))
        return primal_obj <= dual_obj

    def verify_strong_duality(self) -> bool:
        """Verifies c^T x == b_ub^T y == max_val."""
        if not self.x or not self.duals:
            return False

        primal_obj = sum(self.c[j] * self.x[j] for j in range(self.num_vars))
        dual_obj = sum(self.b_ub[i] * self.duals[i] for i in range(self.num_constraints))
        return primal_obj == dual_obj and primal_obj == self.max_val

    def verify_complementary_slackness(self) -> bool:
        """Verifies y_i * (b_i - A_i x) == 0 and x_j * (A_j^T y - c_j) == 0."""
        if not self.x or not self.duals:
            return False

        # y_i * (b_i - A_i x) == 0
        for i in range(self.num_constraints):
            row_sum = sum(self.A_ub[i][j] * self.x[j] for j in range(self.num_vars))
            slack = self.b_ub[i] - row_sum
            if self.duals[i] > Fraction(0) and slack != Fraction(0):
                return False

        # x_j * (A_j^T y - c_j) == 0
        for j in range(self.num_vars):
            col_sum = sum(self.A_ub[i][j] * self.duals[i] for i in range(self.num_constraints))
            surplus = col_sum - self.c[j]
            if self.x[j] > Fraction(0) and surplus != Fraction(0):
                return False

        return True

    def run_all_checks(self) -> bool:
        """Runs all LP property checks."""
        return (
            self.verify_primal_feasibility() and
            self.verify_dual_feasibility() and
            self.verify_weak_duality() and
            self.verify_strong_duality() and
            self.verify_complementary_slackness()
        )
