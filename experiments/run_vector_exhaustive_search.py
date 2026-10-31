"""
Executable Verification Script: Exhaustive Enumeration Search

This script maps small degenerate knapsack states using the exhaustive
search subsystem for exact CR bounding.
"""

import sys
import os
import json
from fractions import Fraction

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.vector_exhaustive_search import VectorExhaustiveSearch

def run_exhaustive_search():
    print("Running Vector Exhaustive Search Experiment...")

    n_dims = 2
    caps = [Fraction(1), Fraction(1)]
    max_items = 3 # Keep it small for tractability

    search = VectorExhaustiveSearch(n_dims=n_dims, capacities=caps)

    worst_cr, worst_seq = search.find_worst_case_cr(max_items=max_items, gamma=Fraction(0))

    print(f"\n--- Exhaustive Search Results (2D, Max Items: {max_items}) ---")
    print(f"Worst Case Competitive Ratio: {float(worst_cr)}")
    print("Worst Case Sequence:")
    for it in worst_seq:
        weights = [float(w) for w in it.weights]
        print(f"  Item {it.item_id}: W={weights}, V={float(it.value)}")

    payload = {
        "n_dims": n_dims,
        "max_items": max_items,
        "worst_cr": float(worst_cr),
        "worst_sequence": [
            {
                "id": it.item_id,
                "weights": [float(w) for w in it.weights],
                "value": float(it.value)
            } for it in worst_seq
        ]
    }

    os.makedirs("results", exist_ok=True)
    with open("results/vector_exhaustive_search.json", "w") as f:
        json.dump(payload, f, indent=2)

    # Generate Markdown Table
    md = "# Vector Exhaustive Search Results\n\n"
    md += f"- **Dimensions:** {n_dims}\n"
    md += f"- **Max Items:** {max_items}\n"
    md += f"- **Worst CR found:** {float(worst_cr):.4f}\n\n"
    md += "### Worst Case Sequence\n\n"
    md += "| Item ID | Weights | Value |\n"
    md += "| :---: | :---: | :---: |\n"
    for it in payload["worst_sequence"]:
        md += f"| {it['id']} | {it['weights']} | {it['value']} |\n"

    with open("results/vector_exhaustive_search.md", "w") as f:
        f.write(md)

    print("\nResults saved to results/vector_exhaustive_search.md")

if __name__ == "__main__":
    run_exhaustive_search()
