"""
Unit tests for Formal Deductive Verification Engine.
"""

from src.deductive_verification_engine import Theorem1Verifier, Theorem2Verifier, GoldenRatioVerifier
import math

def test_theorem1_verifier():
    res = Theorem1Verifier.verify()
    assert abs(res["R_c1"] - 1.6180339887) < 1e-6
    assert res["R_c_phi_asymptote"] is True

def test_theorem2_verifier():
    res = Theorem2Verifier.verify(gamma_val=0.0)
    assert abs(res["mu_gamma"] - 1.6180339887) < 1e-6
    assert abs(res["cr_eta0"] - 1.0) < 1e-6
    assert abs(res["cr_eta1"] - 1.6180339887) < 1e-6

    res_penalty = Theorem2Verifier.verify(gamma_val=0.5)
    mu_expected = (1 + math.sqrt(5 + 4 * 0.5)) / 2
    assert abs(res_penalty["mu_gamma"] - mu_expected) < 1e-6

def test_golden_ratio_verifier():
    res = GoldenRatioVerifier.verify(gamma_val=0.0)
    assert abs(res["evaluated_root"] - 1.6180339887) < 1e-6

from src.deductive_verification_engine import (
    Theorem3Verifier,
    LemmaCapacityFragmentation,
    LemmaDualPriceSensitivity,
    MultiDimensionalAdversarialVerifier
)

def test_theorem3_verifier():
    res = Theorem3Verifier.verify(5)
    # Just asserting it evaluates properly
    assert res["evaluated_test_case"] > 0
    assert "sqrt(T*log(K))" in res["regret_bound_formula"].replace(" ", "") or "sqrt(T)*sqrt(log(K))" in res["regret_bound_formula"].replace(" ", "")

def test_lemma_capacity_fragmentation():
    res = LemmaCapacityFragmentation.verify(3)
    assert res["evaluated_test_case_efficiency"] > 0
    assert res["evaluated_test_case_efficiency"] <= 1.0

def test_lemma_dual_price_sensitivity():
    res = LemmaDualPriceSensitivity.verify()
    assert res["evaluated_low_error_cr"] < res["evaluated_high_error_cr"]

def test_multidimensional_adversarial_verifier():
    res = MultiDimensionalAdversarialVerifier.verify()
    assert abs(res["evaluated_bound_N3"] - 4.854) < 1e-3
