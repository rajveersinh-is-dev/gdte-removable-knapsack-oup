# Manuscript Source and Build Instructions

## Overview
This directory contains the complete scholarly manuscript prepared for submission to:
**The Computer Journal** (Section A: Computer Science Theory, Methods and Tools), published by **Oxford University Press (OUP)** on behalf of the **British Computer Society (BCS)**.

## Files
- `main.tex`: Primary manuscript LaTeX source.
- `references.bib`: Verified BibTeX bibliography.
- `appendix.tex`: Extended technical proofs and inductive potential function derivation.
- `main.pdf`: Compiled camera-ready PDF document (built via Tectonic).

## Compilation Instructions
To build the PDF using Tectonic (a modern standalone TeX engine):
```bash
tectonic paper/main.tex
```

To build using standard TeX Live / pdflatex / latexmk:
```bash
pdflatex main.tex
bibtex main
pdflatex main.tex
pdflatex main.tex
```

## Structure Summary
- **Section 1:** Introduction and problem context.
- **Section 2:** Formal system model and problem formulation.
- **Section 3:** Theoretical analysis, adversarial lower bound, GDTE algorithm, and upper bound theorems.
- **Section 4:** Empirical evaluation and hardware performance counter profiling.
- **Section 5:** Discussion and scientific limitations.
- **Section 6:** Conclusion.
- **Declarations:** Funding, conflicts of interest, data/code availability.
- **Appendix:** Formal potential function inductive proofs.
