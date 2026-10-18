# Hostile Adversarial Peer Review — Round 1

**Manuscript Title:** Guarded Dual-Threshold Eviction for Online Removable Knapsack: Tight Consistency-Robustness Pareto Frontiers under Calibrated Advice and Revocation Penalties  
**Author:** Rajveersinh Vishal Pardeshi (Independent Researcher)  
**Target Venue:** *The Computer Journal* (Section A: Computer Science Theory, Methods and Tools), Oxford University Press  
**Date:** October 18, 2026  

---

## Reviewer A: Technical Validity Specialist

### Summary of Assessment
The paper tackles an important open problem: establishing the consistency-robustness Pareto frontier for online knapsack with item removability and revocation penalties. The mathematical formulation is clean, and the potential function proof for $\mu(\gamma)$ is elegant. However, I have identified three technical vulnerabilities that must be resolved before this paper can be considered mathematically sound.

### Critique and Objections

#### Objection A.1 [MAJOR]: Discretization Gap in Consistency Claim
- **Criticism:** The abstract and Theorem 2 claim unconditional "$1$-consistency" when $\eta = 0$. However, in any discrete online knapsack problem where items have finite non-zero weights $w_i > 0$, boundary effects prevent exact capacity exhaustion. For instance, if knapsack capacity is $1.0$ and items have weight $0.06$, the algorithm packs 16 items (weight 0.96) and cannot fit a 17th item. The offline fractional optimum packs 16.67 items. Thus, the competitive ratio is $1.0 / 0.96 \approx 1.0416$.
- **Required Action:** The claim of $1$-consistency must be explicitly qualified. The theorem must state: "GDTE achieves $1$-consistency in the continuous/infinitesimal regime ($w_{\max} \to 0$) and $1 + \frac{w_{\max}}{B}$ in the discrete regime." The abstract and introduction must not overclaim strict $1.000$ equality on discrete instances.

#### Objection A.2 [MAJOR]: Eviction Granularity under Large Discrete Items
- **Criticism:** In the eviction procedure, an incoming item $I_t$ must satisfy $v_t \ge (\mu(\gamma) + \gamma) v(E_t)$. If the knapsack contains a single large item $I_1$ with $w_1 = 0.95$, and a sequence of 10 micro-items arrives with individual weights $w_t = 0.1$ and densities twice as high as $I_1$, no single micro-item has sufficient value to evict $I_1$ on its own. As a result, all 10 micro-items are rejected, even though their collective value is twice that of $I_1$.
- **Required Action:** Clarify whether the algorithm assumes small items ($w_i \le \epsilon B$) or prove that the competitive ratio bound holds even in this extreme case. Specifically, if $I_1$ is not evicted, $\mathcal{A}$ retains $v(I_1)$, which is already $0.95$ of capacity, meaning $\text{OPT} \le 1.0 \times \rho_{\text{micro}}$, so the competitive ratio remains bounded by $\frac{\rho_{\text{micro}}}{\rho_1}$. The proof must explicitly state the bounded density assumption $\rho_i \in [1, U]$ or proportional scaling.

#### Objection A.3 [MODERATE]: Data Structure Complexity vs. Prototype Implementation
- **Criticism:** Theorem 4 claims $O(\log n)$ worst-case per-item update time via an augmented balanced search tree. However, the Python prototype in `src/gdte.py` sorts candidate items using a list sort ($O(k \log k)$ where $k \le n$). While this is fast for $n=1000$ due to contiguous C memory, it does not match the asymptotic claim of Theorem 4.
- **Required Action:** State clearly in Section 4 that the prototype uses standard list operations for clarity and that the asymptotic $O(\log n)$ bound applies to the augmented tree implementation detailed in Theorem 4.

---

## Reviewer B: Novelty and Scholarly Positioning Specialist

### Summary of Assessment
The paper correctly identifies a fruitful gap between advice complexity and learning-augmented online algorithms. However, the literature positioning must be sharpened to avoid being dismissed by referees familiar with STACS 2024 or ICML 2024.

### Critique and Objections

#### Objection B.1 [CRITICAL/MAJOR]: Differentiation from Böckenhauer et al. (STACS 2024)
- **Criticism:** The manuscript must unequivocally articulate why learning-augmented algorithms with continuous prediction error cannot be reduced to advice complexity. Referees might ask: "Böckenhauer et al. proved that $O(1)$ advice bits suffice for $1+\varepsilon$ in removable knapsack; why do we need GDTE?"
- **Required Action:** The related work must highlight the three decisive distinctions: (1) Advice complexity assumes an infallible oracle providing error-free bits, whereas learning-augmented models assume an untrusted predictor with unknown error $\eta$; (2) Advice complexity cannot model adversarial poisoning or prove smooth error degradation $C + \lambda \eta$; (3) Böckenhauer et al. assume costless removals ($\gamma = 0$), whereas this work establishes the penalty frontier $\mu(\gamma)$ for $\gamma \in [0, 1)$.

#### Objection B.2 [MODERATE]: Citation of Foundational Algorithmic Predictions Literature
- **Criticism:** The manuscript fails to cite Mitzenmacher & Vassilvitskii's landmark survey in CACM (2022) and Angelopoulos et al. (ITCS 2020) on untrusted advice.
- **Required Action:** Add verified citations to Mitzenmacher & Vassilvitskii (2022) and Angelopoulos et al. (2020) in `paper/references.bib` and discuss them in the Related Work section.

#### Objection B.3 [MINOR]: Practical Cloud Motivation vs. Experimental Workloads
- **Criticism:** The introduction motivates the problem using cloud spot instance preemption (e.g., AWS EC2, Google Cloud preemptible VMs). The evaluation should emphasize the Pareto distribution experiments, as Pareto distributions directly model cloud job inter-arrival and execution times.
- **Required Action:** Explicitly map the Pareto and Bimodal benchmark parameters to cloud spot instance trace literature.

---

## Reviewer C: Journal Editor and Methodological Referee

### Summary of Assessment
*The Computer Journal* (Section A) maintains high standards for theoretical computer science and algorithm engineering. The paper fits the journal's scope well, but the submission package and manuscript presentation require significant tightening.

### Critique and Objections

#### Objection C.1 [MAJOR]: Methodological Rigor and Tone
- **Criticism:** Ensure the paper avoids excessive commercial or AI marketing language. Terms like "revolutionary", "game-changing", or "state-of-the-art AI" are inappropriate. The paper is an algorithmic systems paper featuring competitive analysis and discrete optimization; the language should reflect formal theoretical computer science.
- **Required Action:** Cleanse all speculative or grandiose adjectives from the manuscript. State bounds, theorems, and empirical outcomes soberly.

#### Objection C.2 [MAJOR]: Transparency of Author Declarations
- **Criticism:** The journal strictly enforces author integrity. The author must be designated as an Independent Researcher. All placeholders for contact information, ORCID, and mandatory declarations must be transparently organized.
- **Required Action:** Verify that the title page and submission metadata designate Rajveersinh Vishal Pardeshi as an Independent Researcher, with verified contact placeholders.

#### Objection C.3 [MODERATE]: Standalone Limitations Section
- **Criticism:** High-impact journals require an honest discussion of where the proposed approach fails or underperforms.
- **Required Action:** Add a comprehensive, dedicated `Limitations` section detailing: (i) discrete boundary gaps; (ii) revocation penalty extremes ($\gamma \ge 1$); (iii) multi-dimensional capacity extensions (vector knapsack).

---

## Summary of Action Items for Revision Round 1

1. **[THEORY]** Qualify consistency as $1 + \frac{w_{\max}}{B}$ in Theorem 2, abstract, and introduction.
2. **[THEORY]** Clarify item granularity and bounded density assumptions for discrete eviction.
3. **[LITERATURE]** Expand Related Work to emphasize the three fundamental differences from Böckenhauer et al. (STACS 2024), and add citations for Mitzenmacher & Vassilvitskii (2022) and Angelopoulos et al. (ITCS 2020).
4. **[MANUSCRIPT]** Add dedicated `Limitations` section addressing boundary gaps and vector knapsack open questions.
5. **[EDITORIAL]** Maintain strict academic tone appropriate for *The Computer Journal* (Section A).
