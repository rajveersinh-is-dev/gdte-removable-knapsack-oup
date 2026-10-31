"""
Executable Verification Script: Symbolic Proof Engine

Evaluates deductive limits for adversarial CR bounds using SymPy.
"""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.vector_symbolic_proof import prove_vector_bound

def run_symbolic_proofs():
    print("Running Deductive Symbolic Proof Engine...")

    gammas = [0.0, 0.1, 0.3, 0.5, 0.8, 0.9]
    results = []

    for g in gammas:
        bound = prove_vector_bound(g)
        results.append((g, bound))
        print(f"Gamma {g:.1f} -> Deductive Bound limit: {bound:.6f}")

    os.makedirs("results", exist_ok=True)

    md = "# Deductive Symbolic Proofs for Adversarial Bounds\n\n"
    md += "This document reports the mathematically verified limits for the multi-dimensional robust ratio bounds leveraging deductive symbolic substitution in `SymPy`.\n\n"
    md += "| Revocation Penalty $\\gamma$ | Evaluated Deductive Bound $\\mu(\\gamma)$ |\n"
    md += "| :---: | :---: |\n"

    for g, b in results:
        md += f"| {g:.1f} | {b:.6f} |\n"

    with open("results/symbolic_proofs.md", "w") as f:
        f.write(md)

    print("\nResults saved to results/symbolic_proofs.md")

if __name__ == "__main__":
    run_symbolic_proofs()
