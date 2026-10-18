# Formal Research Specification and Falsification Criteria

## 1. Problem Formulation and Exact Definitions

### 1.1 The System Model
- **Capacity:** A single knapsack of capacity $B \in \mathbb{R}^+$ (normalized without loss of generality to $B = 1$).
- **Arrival Sequence:** An online sequence of items $\sigma = \langle I_1, I_2, \dots, I_n \rangle$ arriving sequentially.
- **Item Descriptor:** Each item $I_t = (w_t, v_t)$ is characterized by:
  - Weight (size): $w_t \in (0, B]$;
  - Value: $v_t > 0$;
  - Value density: $\rho_t = \frac{v_t}{w_t} > 0$.
- **Admissible Decision:** Upon arrival of $I_t$, the online algorithm must either:
  1. *Reject* $I_t$: The knapsack state remains $S_t = S_{t-1}$;
  2. *Accept* $I_t$: The algorithm selects a subset of currently packed items $E_t \subseteq S_{t-1}$ to evict (where $E_t = \emptyset$ if $w(S_{t-1}) + w_t \le B$) such that:
     $$w(S_{t-1} \setminus E_t) + w_t \le B$$
     The new state is $S_t = (S_{t-1} \setminus E_t) \cup \{I_t\}$.
  - **Irrevocability of Eviction:** Any evicted item $e \in E_t$ is permanently discarded and cannot be re-admitted at any subsequent step $\tau > t$.

### 1.2 Revocation Penalty Model
- Each eviction of an accepted item $e \in E_t$ incurs a revocation penalty fraction $\gamma \in [0, 1)$ applied to its original value $v_e$.
- The net terminal value achieved by the online algorithm is:
  $$\text{NetALG}(\sigma) = \sum_{i \in S_n} v_i - \gamma \sum_{t=1}^n \sum_{e \in E_t} v_e$$
  - When $\gamma = 0$, the setting corresponds to standard unpenalized preemption ($\text{NetALG} = v(S_n)$).
  - When $\gamma \to 1$, evicting an item forfeits all net gain, approaching the irrevocable packing regime.

### 1.3 Machine Learning Advice Model
- Prior to sequence processing, the algorithm is equipped with a scalar prediction $\hat{\theta} \in \mathbb{R}^+$.
- In the optimal offline solution $\text{OPT}(\sigma)$, let $\theta^* \in \mathbb{R}^+$ denote the marginal clearing density:
  $$\theta^* = \inf \left\{ \rho \in \mathbb{R}^+ : \sum_{i \in \sigma : \rho_i > \rho} w_i \le B \right\}$$
- **Normalized Prediction Error Metric:**
  $$\eta = \frac{|\theta^* - \hat{\theta}|}{\max(\theta^*, \hat{\theta})} \in [0, 1]$$
  - $\eta = 0$: Perfect prediction ($\hat{\theta} = \theta^*$).
  - $\eta \to 1$: Catastrophic / adversarial prediction error ($\hat{\theta} \to 0$ or $\hat{\theta} \to \infty$).

### 1.4 Theoretical Performance Metrics
For any sequence $\sigma$ with offline optimal value $v(\text{OPT}(\sigma))$:
1. **Consistency ($C$):** The competitive ratio when the prediction is perfectly accurate:
   $$C = \sup_{\sigma : \eta(\sigma, \hat{\theta}) = 0} \frac{v(\text{OPT}(\sigma))}{\text{NetALG}(\sigma)}$$
2. **Robustness ($R$):** The worst-case competitive ratio under arbitrary adversarial predictions:
   $$R = \sup_{\hat{\theta} \in \mathbb{R}^+} \sup_\sigma \frac{v(\text{OPT}(\sigma))}{\text{NetALG}(\sigma)}$$
3. **Smooth Degradation Rate ($\lambda$):** A continuous upper bound on the competitive ratio:
   $$\text{CR}(\sigma, \hat{\theta}) \le C + \lambda \cdot \eta$$

---

## 2. Intended Theoretical Contributions

1. **Information-Theoretic Adversarial Lower Bound:**
   Prove that for proportional instances ($v_i = w_i$) with costless eviction ($\gamma = 0$), any deterministic online algorithm achieving consistency $C \in [1, \phi)$ must satisfy:
   $$R \ge \frac{\phi}{1 - (\phi - 1)(C - 1)}$$
   where $\phi = \frac{1+\sqrt{5}}{2} \approx 1.618034$.
2. **Design of the Guarded Dual-Threshold Eviction (GDTE) Algorithm:**
   Formulate a deterministic online algorithm combining:
   - An *optimistic threshold* $\tau_{\text{opt}}(\hat{\theta}, \alpha)$ calibrated by prediction confidence;
   - A *conservative state-dependent guard* $\tau_{\text{guard}}(S_t)$ ensuring that eviction only occurs when the incoming density strictly justifies the capacity trade-off;
   - An eviction policy that discards the minimum-density items first.
3. **Upper Bound Theorems:**
   - **$1$-Consistency:** When $\eta = 0$, GDTE achieves $1$-consistency in fractional/infinitesimal settings and $1 + \epsilon$ for discrete items with $w_{\max} \le \epsilon B$.
   - **Tight $\phi$-Robustness:** For any arbitrary prediction $\hat{\theta}$, GDTE achieves $R \le \phi \approx 1.618$ for proportional instances.
   - **Penalty Robustness Frontier:** For revocation penalty $\gamma \in [0, 1)$, GDTE achieves $R(\gamma) \le \frac{1 + \sqrt{5 + 4\gamma}}{2}$.
   - **Smooth Error Degradation:** Competitive ratio degrades as $1 + (\phi - 1)\eta$.
4. **Algorithmic Line-Rate Implementation:**
   Implement GDTE using an augmented binary search tree / dual-heap data structure achieving worst-case $O(\log n)$ time per item arrival.

---

## 3. Falsification Criteria and Validation Tests

The theoretical claims shall be considered **falsified** if any of the following occur:
1. **Lower Bound Counterexample:** An algorithm is constructed that simultaneously achieves consistency $C < \phi$ and robustness $R < \frac{\phi}{1 - (\phi - 1)(C - 1)}$.
2. **Robustness Violation:** An adversarial arrival sequence $\sigma$ is generated under which GDTE exhibits a competitive ratio strictly exceeding $\phi = 1.618034$ (for $\gamma = 0$) or exceeding $R(\gamma)$.
3. **Consistency Failure:** An instance with $\eta = 0$ is found where GDTE achieves a competitive ratio worse than $1 + \frac{w_{\max}}{B}$.
4. **Computational Inconsistency:** In-process hardware performance counter benchmarks reveal asymptotic per-item latency worse than $O(\log n)$.
5. **Incomplete Proof Invariant:** Any step in the charging argument or potential function fails to hold under extreme boundary conditions (e.g., single large item $w_1 = B$ followed by micro-items $w_i = \epsilon$).

---

## 4. Minimum Conditions for Positive Verification

Before marking any result verified:
1. Every lemma and theorem must have a complete deductive mathematical proof with explicit quantifier verification.
2. The exact algorithm must be implemented in clean Python code (`src/`) with zero external commercial solver dependencies.
3. An automated test suite (`tests/`) must execute 100% passing tests including property-based randomized fuzzing over $\ge 1,000$ adversarial sequences.
4. An empirical experiment suite (`experiments/`) must benchmark GDTE against classical online heuristics (Greedy, Iwama-Taketomi Golden Ratio, LRU-style eviction, and Clairvoyant Offline Optimum) over synthetic distributions (Uniform, Pareto, Weibull, Bimodal) and realistic trace workloads.
5. All timings must be measured via high-resolution hardware performance counters (`QueryPerformanceCounter`) over $\ge 20$ iterations preceded by at least 5 discarded warmups.
