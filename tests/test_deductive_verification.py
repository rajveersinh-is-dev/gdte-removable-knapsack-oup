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
