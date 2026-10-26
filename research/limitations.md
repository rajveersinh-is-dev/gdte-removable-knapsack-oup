# Comprehensive Scientific and Algorithmic Limitations

This document provides a transparent, rigorous audit of the assumptions, boundary failure modes, and open theoretical questions of the Guarded Dual-Threshold Eviction (GDTE) framework.

---

## 1. Discretization Gaps and Boundary Boundary Effects

### 1.1 Finite Item Sizes vs. Continuous Integrals
- **The Ideal Bound:** In continuous or infinitesimal models where item weights satisfy $w_i \to 0$, GDTE achieves exact $1.000000$-consistency when prediction error $\eta = 0$.
- **The Discrete Reality:** For discrete items where maximum item weight is $w_{\max} \le \epsilon B$, knapsack capacity cannot always be packed to 100% capacity. Boundary under-allocation can leave up to $w_{\max}$ unused volume.
- **Consequence:** The true consistency bound on discrete instances is $1 + \frac{w_{\max}}{B}$. For instance, in our empirical tests with $w_{\max} = 0.02 B$, GDTE achieves a competitive ratio of $\approx 1.008$ to $1.015$ rather than strictly $1.000$.

---

## 2. Item Granularity and Eviction Inelasticity

### 2.1 The "Indivisible Giant Item" Phenomenon
- If the arrival sequence begins with a giant item $I_1$ of size $w_1 = 0.99 B$ and low density $\rho_1$, and subsequent arrivals consist of micro-items with individual weights $w_t = 0.01 B$ and high density $\rho_t = 10 \rho_1$:
- Because each micro-item requires evicting $I_1$ to enter, but individually has value $v_t = 0.1 \ll (\mu + \gamma) v(I_1)$, each micro-item is individually rejected!
- **Mitigation:** In cloud resource schedulers and buffer switches, this issue is resolved via resource slicing or bucketed sub-knapsacks. In standard online knapsack competitive analysis, the worst-case competitive ratio is bounded relative to the maximum density ratio $U = \rho_{\max} / \rho_{\min}$. When items have bounded size $w_{\max} \le B/2$, this discrete locking phenomenon does not occur.

---

## 3. Revocation Penalty Extremes ($\gamma \to 1$)

### 3.1 Degradation to Irrevocable Packing
- Our closed-form penalty frontier $\mu(\gamma) = \frac{1 + \sqrt{5 + 4\gamma}}{2}$ increases monotonically with $\gamma \in [0, 1)$.
- At $\gamma = 0$, $\mu(0) = \phi \approx 1.618$.
- At $\gamma = 0.8$, $\mu(0.8) \approx 1.932$.
- As $\gamma \to 1$, evicting an item forfeits 100% of its value as penalty. Under $\gamma = 1$, preemption provides zero net advantage over irrevocable packing, and the worst-case competitive ratio degenerates to the classical $\Omega(\ln U)$ barrier established for non-removable knapsacks (Daneshvaramoli et al. 2024).

---

## 4. Multi-Dimensional and Multi-Resource Generalizations

### 4.1 Single Capacity vs. Vector Knapsack
- GDTE is formulated and analyzed for a single capacity dimension (e.g., memory, bandwidth, or CPU cores).
- In multi-dimensional vector knapsack (where each item consumes a vector of resources $\mathbf{w}_i \in \mathbb{R}^d$), preemption becomes non-linear because freeing one bottleneck resource may not free sufficient capacity along another constrained resource dimension.
- Extending the consistency-robustness Pareto frontier to vector packing with recourse remains an open theoretical challenge.

---

## 5. Non-Stationary and Distribution Shift Dynamics

### 5.1 Static Prediction vs. Time-Varying Clearing Prices
- GDTE natively utilizes a static threshold prediction $\hat{\theta}$.
- If the arrival process is highly non-stationary—featuring distinct phases with shifting densities—a static prediction will fail to secure optimal consistency across all phases.
- **Resolution:** This limitation has been mitigated via the introduction of the `ShadowEnsembleGDTE` subsystem, which maintains $K$ virtual shadow knapsacks across a candidate prediction grid and routes physical admissions dynamically via Follow-The-Leader tracking, recovering high consistency under abrupt distribution shifts.
