"""
Property-based testing for Exact Two-Phase Simplex using the LP Verification framework.
"""

import pytest
import random
from fractions import Fraction
from src.exact_simplex import solve_lp_exact
from src.exact_lp_verifier import ExactLPVerifier

def generate_random_lp(num_vars: int, num_constraints: int, seed: int):
    random.seed(seed)
    # Generate objective c
    c = [Fraction(random.randint(1, 10)) for _ in range(num_vars)]

    # Generate A_ub and b_ub
    A_ub = []
    b_ub = []
    for _ in range(num_constraints):
        row = [Fraction(random.randint(1, 10)) for _ in range(num_vars)]
        A_ub.append(row)
        b_ub.append(Fraction(random.randint(10, 50)))

    return c, A_ub, b_ub

@pytest.mark.parametrize("seed", list(range(10)))
def test_randomized_lp_properties(seed):
    num_vars = 3
    num_constraints = 4
    c, A_ub, b_ub = generate_random_lp(num_vars, num_constraints, seed)

    x, max_val, duals = solve_lp_exact(c, A_ub, b_ub)

    assert x is not None
    assert max_val is not None
    assert duals is not None

    verifier = ExactLPVerifier(c, A_ub, b_ub, x, max_val, duals)

    assert verifier.verify_primal_feasibility(), "Primal feasibility failed"
    assert verifier.verify_dual_feasibility(), "Dual feasibility failed"
    assert verifier.verify_weak_duality(), "Weak duality failed"
    assert verifier.verify_strong_duality(), "Strong duality failed"
    assert verifier.verify_complementary_slackness(), "Complementary slackness failed"

def test_degenerate_lp():
    # Example of a degenerate LP
    c = [Fraction(1), Fraction(1)]
    A_ub = [
        [Fraction(1), Fraction(0)],
        [Fraction(0), Fraction(1)],
        [Fraction(1), Fraction(1)]
    ]
    b_ub = [Fraction(1), Fraction(1), Fraction(2)]

    x, max_val, duals = solve_lp_exact(c, A_ub, b_ub)
    assert x is not None

    verifier = ExactLPVerifier(c, A_ub, b_ub, x, max_val, duals)
    assert verifier.run_all_checks()

def test_edge_case_zero_objective():
    c = [Fraction(0), Fraction(0)]
    A_ub = [
        [Fraction(1), Fraction(1)]
    ]
    b_ub = [Fraction(10)]

    x, max_val, duals = solve_lp_exact(c, A_ub, b_ub)
    assert x is not None

    verifier = ExactLPVerifier(c, A_ub, b_ub, x, max_val, duals)
    assert verifier.run_all_checks()
