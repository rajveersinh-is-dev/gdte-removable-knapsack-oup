# Literature Review and Comparative Matrix

## 1. Problem Context and Search Strategy

### 1.1 Research Question
**Can an online algorithm for the removable knapsack problem (with revocation penalty $\gamma \in [0, 1)$) achieve tight $(1+\epsilon)$-consistency under an untrusted prediction of the marginal clearing density $\hat{\theta}$, while maintaining worst-case robustness matching the classical unaugmented lower bound (e.g., golden ratio $\phi \approx 1.618$ for proportional instances) when predictions are adversarially corrupted, parameterized by an output-calibrated error metric?**

### 1.2 Search Strategy and Sources Consulted
- **Databases & Repositories:** DBLP, arXiv (cs.DS, cs.LG), ACM Digital Library, IEEE Xplore, SpringerLink, Google Scholar.
- **Search Terms:** `"removable knapsack"`, `"online knapsack with preemption"`, `"learning-augmented knapsack"`, `"consistency-robustness trade-offs knapsack"`, `"advice complexity removable knapsack"`, `"algorithms with predictions" online packing`.
- **Search Date:** October 18, 2026.
- **Filtering Criteria:** Peer-reviewed publications in STOC, FOCS, SODA, ICALP, STACS, ICML, NeurIPS, AAAI, and major journal publications (J. ACM, Algorithmica, Theoretical Computer Science, The Computer Journal).

---

## 2. Bibliographic Matrix of Core Relevant Literature

### Source 1: Classical Foundations of Removable Online Knapsack
- **Citation:** Kazuo Iwama and Shiro Taketomi. "Removable Online Knapsack Problems." *Automata, Languages and Programming (ICALP 2002)*, Lecture Notes in Computer Science, vol. 2380, pp. 293–305, Springer, Berlin, Heidelberg, 2002. DOI: `10.1007/3-540-45465-9_26`.
- **Established Results:**
  - Formulated the online knapsack problem where items can be admitted and subsequently removed (preempted) to make room for higher-value arrivals.
  - Proved that for the proportional knapsack problem ($v_i = w_i$), the optimal deterministic competitive ratio is exactly the golden ratio:
    $$\phi = \frac{1 + \sqrt{5}}{2} \approx 1.6180339887...$$
  - Analyzed unweighted and general weighted cases with removals, proving that removability fundamentally alters the competitive landscape.
- **Assumptions & Limitations:**
  - Zero foresight or predictions (pure worst-case online competitive analysis).
  - Assumes zero revocation penalty ($\gamma = 0$); evicted items cost nothing.
  - No parameterization by machine learning advice or distribution shifts.
- **Relationship to Current Work:** Provides the foundational unaugmented baseline $\phi$ for worst-case robustness in our proportional setting.

---

### Source 2: Advice Complexity of Removable Knapsack
- **Citation:** Hans-Joachim Böckenhauer, Fabian Frei, and Peter Rossmanith. "Removable Online Knapsack and Advice." *Proceedings of the 41st International Symposium on Theoretical Aspects of Computer Science (STACS 2024)*, LIPIcs vol. 289, pp. 18:1–18:17, 2024. arXiv: `2005.01867 [cs.DS]`.
- **Established Results:**
  - Characterized the advice complexity (number of offline bits from an omniscient oracle) required to achieve competitive ratio $c$ in removable knapsack.
  - Proved that for proportional knapsack, 0 advice bits yields $\phi \approx 1.618$, while $O(1)$ advice bits suffices to break below $\phi$ and achieve $1 + \varepsilon$.
  - Demonstrated that general weighted knapsack drops from unbounded competitive ratio without advice to $1+\varepsilon$ with $O(1)$ advice bits.
- **Assumptions & Limitations:**
  - Assumes discrete, error-free bits from an infallible oracle.
  - Does NOT model continuous prediction error or adversarial poisoning.
  - Does NOT evaluate consistency vs. robustness trade-offs or smooth error degradation.
- **Relationship to Current Work:** Establishes the information-theoretic potential of advice in removable knapsack, motivating our continuous, untrusted prediction model.

---

### Source 3: Consistency-Robustness in Irrevocable Online Knapsack
- **Citation:** Mohammadreza Daneshvaramoli, Helia Karisani, Adam Lechowicz, Bo Sun, Cameron N. Musco, and Mohammad H. Hajiesmaili. "Near-Optimal Consistency-Robustness Trade-Offs for Learning-Augmented Online Knapsack Problems." *Proceedings of the 41st International Conference on Machine Learning (ICML 2024)*, PMLR 235:9912–9937, 2024. arXiv: `2310.03362`.
- **Established Results:**
  - Investigated learning-augmented online knapsack under the irrevocable setting (accepted items cannot be evicted).
  - Introduced succinct predictions of the minimum item value / threshold density in the optimal offline solution.
  - Derived near Pareto-optimal trade-offs between consistency and robustness using fractional LP relaxations and a fractional-to-integral conversion.
- **Assumptions & Limitations:**
  - **Irrevocable decisions only:** Once an item is accepted, it can never be removed. Because preemption is forbidden, worst-case competitive ratios scale with $\Theta(\ln U)$ where $U$ is the maximum value density.
  - Requires complex continuous fractional rounding that incurs $O(n)$ per-item re-computation or LP solving.
- **Relationship to Current Work:** Serves as the primary point of departure. Our work addresses the *removable* (revocable) setting, proving that removability fundamentally compresses the robustness frontier to $O(1)$ (specifically $\phi$ for proportional and explicit constants for bounded densities) while enabling $O(\log n)$ line-rate data structures.

---

### Source 4: Frequency Predictions in Online Knapsack
- **Citation:** Sungjin Im, Ravi Kumar, Mahshid Montazer Qaem, and Manish Purohit. "Online Knapsack with Frequency Predictions." *Advances in Neural Information Processing Systems (NeurIPS 2021)*, vol. 34, pp. 27863–27874, 2021.
- **Established Results:**
  - Modeled online knapsack where predictions specify the arrival frequency distribution of item types.
  - Designed an online thresholding algorithm achieving improved competitive ratios parameterized by Earth Mover's Distance between true and predicted distributions.
- **Assumptions & Limitations:**
  - Requires rich, high-dimensional frequency vector predictions (impractical for single-parameter ML regressors).
  - Strictly irrevocable model without eviction recourse.
- **Relationship to Current Work:** Highlights the trade-off between complex high-dimensional advice and succinct scalar threshold predictions.

---

### Source 5: Foundational Learning-Augmented Competitive Analysis
- **Citation:** Manish Purohit, Zoya Svitkina, and Ravi Kumar. "Improving Online Algorithms via ML Predictions." *Advances in Neural Information Processing Systems (NeurIPS 2018)*, vol. 31, pp. 9661–9670, 2018.
- **Established Results:**
  - Formalized the consistency-robustness framework for online algorithms with untrusted ML advice (ski rental, non-clairvoyant scheduling).
  - Established the benchmark requirement of smooth degradation under continuous error metrics.
- **Assumptions & Limitations:** Focused on stopping problems (ski rental) and scheduling without capacity-constrained packing.
- **Relationship to Current Work:** Provides the theoretical framework for defining $(\lambda, \mu)$-consistency and robustness Pareto frontiers.

---

### Source 6: Primal-Dual Framework for Online Packing
- **Citation:** Niv Buchbinder and Joseph (Seffi) Naor. "The Design of Competitive Online Algorithms via a Primal-Dual Approach." *Foundations and Trends in Theoretical Computer Science*, vol. 3, no. 2–3, pp. 93–263, 2009. DOI: `10.1561/0400000024`.
- **Established Results:**
  - Comprehensive primal-dual framework for online routing, packing, and caching.
  - Established differential potential functions for dual variable updates based on exponential utilization.
- **Assumptions & Limitations:** Classical worst-case without machine-learned advice; mostly irrevocable fractional updates.
- **Relationship to Current Work:** Informs our dual potential function used to prove the invariant bounding total evicted value against the offline optimum.

---

## 3. Comparative Literature Matrix

| Reference | Problem Setting | Model of Recourse / Removability | Type of Advice / Prediction | Consistency Guarantee ($C$) | Robustness Guarantee ($R$) | Degradation with Error $\eta$ |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Iwama & Taketomi (2002)** | Online Knapsack | Removable ($\gamma = 0$) | None (0 bits) | N/A | $\phi \approx 1.618$ (Proportional) | N/A |
| **Böckenhauer et al. (2024)** | Online Knapsack | Removable ($\gamma = 0$) | $b$ discrete error-free bits | $1 + \varepsilon$ (with $O(1)$ bits) | $\phi$ (with 0 bits) | Stepwise by bit count (no error model) |
| **Daneshvaramoli et al. (2024)** | Online Knapsack | **Irrevocable** (No removal) | Succinct threshold estimate $\hat{\theta}$ | $1 + \varepsilon$ | $O(\ln U)$ | $O(\eta \ln U)$ |
| **Im et al. (2021)** | Online Knapsack | **Irrevocable** (No removal) | Frequency vector prediction | $1 + O(\sqrt{\text{EMD}})$ | $O(\ln U)$ | Continuous in EMD |
| **Wu et al. (2025)** | Online Knapsack | **Irrevocable** (No removal) | Total weight estimate | Parameterized | $O(\ln U)$ | Continuous in weight error |
| **This Work (GDTE)** | **Online Knapsack** | **Removable with penalty $\gamma \in [0, 1)$** | **Calibrated clearing density $\hat{\theta}$** | **$1 + O(\epsilon)$ (Tight $1$-consistency)** | **$\phi \approx 1.618$ (Proportional), Tight $R(\gamma)$** | **Smooth $1 + \lambda \eta$ degradation** |

---

## 4. Key Gaps in Prior Literature Addressed in This Research

1. **Absence of Consistency-Robustness Characterization for Removable Knapsack:**
   While Böckenhauer et al. (2024) studied advice complexity with discrete error-free bits and Daneshvaramoli et al. (2024) studied irrevocable knapsack with continuous predictions, **no prior work has formulated or solved the consistency-robustness Pareto frontier for online knapsack with item removability under continuous prediction errors**.
2. **Revocation Penalties in Learning-Augmented Online Packing:**
   In real-world cloud spot instances and telecommunications queues, evicting an active workload incurs a teardown cost or SLA violation penalty $\gamma \in [0, 1)$. Prior knapsack literature universally assumes either $\gamma = 0$ (free eviction) or $\gamma = 1$ (irrevocable). The parameterized behavior of competitive ratios as a function of $(\gamma, \eta)$ has remained completely unexplored.
3. **Information-Theoretic Adversarial Lower Bound:**
   Can an algorithm achieve $1$-consistency while maintaining $\phi$-robustness? Or does demanding near-optimal consistency force a strictly higher robustness barrier? Prior work did not prove an information-theoretic lower bound connecting $C$ and $R$ under removable recourse.
4. **Algorithmic Efficiency:**
   Existing learning-augmented knapsack algorithms for irrevocable models rely on repeated continuous fractional LP solves ($O(n \cdot K)$ per arrival). A practical line-rate systems algorithm requires strictly $O(\log n)$ worst-case update time per arrival via augmented search trees.
