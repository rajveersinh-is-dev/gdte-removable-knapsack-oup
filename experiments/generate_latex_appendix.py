"""
Script to generate LaTeX appendix containing verified formal deductions from the
SymPy-based deductive verification engine.
"""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.deductive_verification_engine import (
    Theorem1Verifier,
    Theorem2Verifier,
    GoldenRatioVerifier,
    DantzigBoundVerifier,
    Theorem3Verifier,
    LemmaCapacityFragmentation,
    LemmaDualPriceSensitivity,
    MultiDimensionalAdversarialVerifier
)

def generate_appendix():
    os.makedirs("paper", exist_ok=True)
    out_path = "paper/generated_appendix.tex"

    with open(out_path, "w") as f:
        f.write("% Auto-generated Formal Deductions Appendix\n")
        f.write("% Generated via SymPy deductive verification engine.\n\n")
        f.write("\\section{Automated Formal Verifications}\n\n")
        f.write("This appendix contains the precise symbolic evaluations computed directly by the SymPy engine, verifying the structural properties of our theorems and algorithmic boundaries.\n\n")

        # Theorem 1
        t1_res = Theorem1Verifier.verify()
        f.write("\\subsection{Theorem 1: Adversarial Lower Bound}\n")
        f.write("\\begin{itemize}\n")
        f.write(f"\\item Robustness limit at $C=1$: {t1_res['R_c1']:.6f}\n")
        f.write(f"\\item Asymptotic behavior as $C \\to \\phi + 1$: {'Proven $\\infty$' if t1_res['R_c_phi_asymptote'] else 'Finite'}\n")
        f.write("\\end{itemize}\n\n")

        # Theorem 2
        t2_res = Theorem2Verifier.verify(0.0)
        f.write("\\subsection{Theorem 2: GDTE Consistency and Robustness}\n")
        f.write("\\begin{itemize}\n")
        f.write(f"\\item Evaluated $\\mu(\\gamma=0)$: {t2_res['mu_gamma']:.6f}\n")
        f.write(f"\\item Consistency limit ($CR$ at $\\eta=0$): {t2_res['cr_eta0']:.6f}\n")
        f.write(f"\\item Robustness limit ($CR$ at $\\eta=1$): {t2_res['cr_eta1']:.6f}\n")
        f.write("\\end{itemize}\n\n")

        # Theorem 3
        t3_res = Theorem3Verifier.verify(5)
        f.write("\\subsection{Theorem 3: Dynamic GDTE Tracking Error Bounds}\n")
        f.write("\\begin{itemize}\n")
        f.write(f"\\item Symbolic Regret Bound: ${t3_res['regret_bound_formula']}$\n")
        f.write(f"\\item Evaluated Test Case ($K=10, T=1000, S=5$): {t3_res['evaluated_test_case']:.6f}\n")
        f.write("\\end{itemize}\n\n")

        # Golden Ratio
        gr_res = GoldenRatioVerifier.verify(0.0)
        f.write("\\subsection{Golden Ratio Expansion Roots}\n")
        f.write("\\begin{itemize}\n")
        formula = gr_res['positive_root_formula'].replace('sqrt', '\\sqrt')
        f.write(f"\\item Symbolic Root Formula: ${formula}$\n")
        f.write(f"\\item Evaluated Root ($\\gamma=0$): {gr_res['evaluated_root']:.6f}\n")
        f.write("\\end{itemize}\n\n")

        # Dantzig Bound
        dz_res = DantzigBoundVerifier.verify()
        f.write("\\subsection{Dantzig Bound Exact Fractional Limit}\n")
        f.write("\\begin{itemize}\n")
        dz_formula = dz_res['bound_formula']
        f.write(f"\\item Formal Bound Equation: ${dz_formula}$\n")
        f.write(f"\\item Evaluated Test Case ($W=3, V=6, C=10$): {dz_res['evaluated_test_case']:.6f}\n")
        f.write(f"\\item Continuous Limit as $W \\to 0$: {'Proven $\\infty$' if dz_res['limit_w_0_is_inf'] else 'Finite'}\n")
        f.write(f"\\item Density Equality Holding: {'Yes' if dz_res['density_equality_holds'] else 'No'}\n")
        f.write("\\end{itemize}\n\n")

        # Lemma Capacity Fragmentation
        lcf_res = LemmaCapacityFragmentation.verify(3)
        f.write("\\subsection{Lemma: Capacity Fragmentation in Multi-Dimensional Knapsack}\n")
        f.write("\\begin{itemize}\n")
        f.write(f"\\item Fragmentation Bound Formula: ${lcf_res['fragmentation_bound_formula']}$\n")
        f.write(f"\\item Efficiency Limit Formula: ${lcf_res['efficiency_limit_formula']}$\n")
        f.write(f"\\item Evaluated Test Case ($C=1, W_{{max}}=0.05, N=3$): {lcf_res['evaluated_test_case_efficiency']:.6f}\n")
        f.write("\\end{itemize}\n\n")

        # Lemma Dual Price Sensitivity
        lds_res = LemmaDualPriceSensitivity.verify()
        f.write("\\subsection{Lemma: Dual Price Prediction Sensitivity}\n")
        f.write("\\begin{itemize}\n")
        f.write(f"\\item Sensitivity Formula: ${lds_res['sensitivity_formula']}$\n")
        f.write(f"\\item Evaluated Low Error ($N=2, \\eta=0.1$): {lds_res['evaluated_low_error_cr']:.6f}\n")
        f.write(f"\\item Evaluated High Error ($N=5, \\eta=0.9$): {lds_res['evaluated_high_error_cr']:.6f}\n")
        f.write("\\end{itemize}\n\n")

        # Multi-Dimensional Adversarial Verifier
        mda_res = MultiDimensionalAdversarialVerifier.verify()
        f.write("\\subsection{Multi-Dimensional Adversarial Worst-Case Limits}\n")
        f.write("\\begin{itemize}\n")
        f.write(f"\\item Multi-Dimensional CR Bound: ${mda_res['md_bound_formula']}$\n")
        f.write(f"\\item Evaluated Bound ($N=3, \\mu=1.618$): {mda_res['evaluated_bound_N3']:.6f}\n")
        f.write("\\end{itemize}\n\n")

    print(f"Generated deductive appendix at {out_path}")

if __name__ == "__main__":
    generate_appendix()
