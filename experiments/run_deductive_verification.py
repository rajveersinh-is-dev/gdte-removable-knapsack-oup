"""
Experiment script executing the Formal Deductive Verification Engine.
"""

import sys
import os
import json

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.deductive_verification_engine import (
    Theorem1Verifier, Theorem2Verifier, GoldenRatioVerifier,
    Theorem3Verifier, LemmaCapacityFragmentation, LemmaDualPriceSensitivity,
    MultiDimensionalAdversarialVerifier,
    ContinuousVectorDensityVerifier
)

def run_deductive_verification():
    print("Running Formal Deductive Verification...")

    results = {}

    # Theorem 1
    print("Verifying Theorem 1...")
    res_t1 = Theorem1Verifier.verify()
    results["Theorem_1"] = res_t1
    print(f"  R(C=1) = {res_t1['R_c1']}")
    print(f"  R(C->phi) Asymptote = {res_t1['R_c_phi_asymptote']}")

    # Theorem 2 (Sweep gamma)
    print("Verifying Theorem 2...")
    results["Theorem_2"] = {}
    for gamma in [0.0, 0.2, 0.5, 0.8]:
        res_t2 = Theorem2Verifier.verify(gamma)
        results["Theorem_2"][f"gamma_{gamma}"] = res_t2
        print(f"  Gamma: {gamma}")
        print(f"    mu(gamma) = {res_t2['mu_gamma']}")
        print(f"    CR(eta=0) = {res_t2['cr_eta0']}")
        print(f"    CR(eta=1) = {res_t2['cr_eta1']}")

    # Theorem 3
    print("Verifying Theorem 3...")
    res_t3 = Theorem3Verifier.verify(5)
    results["Theorem_3"] = res_t3
    print(f"  Regret Evaluated = {res_t3['evaluated_test_case']}")

    # Lemmas
    print("Verifying Lemma: Capacity Fragmentation...")
    res_lcf = LemmaCapacityFragmentation.verify(3)
    results["Lemma_Capacity_Fragmentation"] = res_lcf
    print(f"  Efficiency Limit = {res_lcf['evaluated_test_case_efficiency']}")

    print("Verifying Lemma: Dual Price Sensitivity...")
    res_lds = LemmaDualPriceSensitivity.verify()
    results["Lemma_Dual_Price_Sensitivity"] = res_lds
    print(f"  High Error CR = {res_lds['evaluated_high_error_cr']}")

    print("Verifying Multi-Dimensional Adversarial Bounds...")
    res_mda = MultiDimensionalAdversarialVerifier.verify()
    results["Multi_Dimensional_Adversarial"] = res_mda
    print(f"  CR Bound N=3 = {res_mda['evaluated_bound_N3']}")


    print("Verifying Continuous Vector Density Limits...")
    res_cvd = ContinuousVectorDensityVerifier.verify()
    results["Continuous_Vector_Density"] = res_cvd
    print(f"  Uniform Limit = {res_cvd['uniform_eval']}")
    print(f"  Bimodal Limit = {res_cvd['bimodal_eval']}")

    # Golden Ratio
    print("Verifying Golden Ratio Expansion...")
    results["Golden_Ratio"] = {}
    for gamma in [0.0, 0.2, 0.5, 0.8]:
        res_gr = GoldenRatioVerifier.verify(gamma)
        results["Golden_Ratio"][f"gamma_{gamma}"] = res_gr

    os.makedirs("results", exist_ok=True)
    with open("results/deductive_verification.json", "w") as f:
        json.dump(results, f, indent=2)

    print("\nResults saved to results/deductive_verification.json")

if __name__ == "__main__":
    run_deductive_verification()
