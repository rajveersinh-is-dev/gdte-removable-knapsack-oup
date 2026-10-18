To:  
The Editorial Office  
*The Computer Journal*  
Section A: Computer Science Theory, Methods and Tools  
Oxford University Press / BCS, The Chartered Institute for IT  

**Date:** October 18, 2026  

**Subject:** Submission of Original Research Manuscript: *"Guarded Dual-Threshold Eviction for Online Removable Knapsack: Tight Consistency-Robustness Pareto Frontiers under Calibrated Advice and Revocation Penalties"*  

Dear Editors-in-Chief and Editorial Board,

I am pleased to submit our original research manuscript titled **"Guarded Dual-Threshold Eviction for Online Removable Knapsack: Tight Consistency-Robustness Pareto Frontiers under Calibrated Advice and Revocation Penalties"** for consideration as a **Regular Paper** in **Section A (Computer Science Theory, Methods and Tools)** of *The Computer Journal*.

### Context and Principal Contributions
The online knapsack problem with revocable commitments (item removability/preemption) is a fundamental abstraction for cloud computing spot-instance scheduling, line-rate network switch buffer management, and dynamic auction design. While the learning-augmented algorithms paradigm has recently demonstrated that machine-learned predictions can bypass classical worst-case competitive bounds, existing theoretical frameworks suffer from three severe limitations:
1. They focus almost exclusively on irrevocable packing, where the worst-case competitive ratio is bound by $\Theta(\ln U)$, and rely on computationally expensive fractional LP relaxations ($O(n)$ per arrival) unsuitable for line-rate systems.
2. The few works exploring advice in removable knapsack (e.g., Böckenhauer et al., STACS 2024) operate strictly within the advice complexity model—assuming an infallible oracle providing discrete error-free bits—and cannot model continuous prediction error, adversarial poisoning, or smooth error degradation.
3. They ignore eviction/revocation penalties ($\gamma \in [0, 1)$), which are ubiquitous in production cloud and networking systems.

In this paper, we formulate and resolve the problem of **Learning-Augmented Online Removable Knapsack under Continuous Advice and Revocation Penalties**:
- **Adversarial Lower Bound:** We prove that any deterministic online algorithm achieving consistency $C \in [1, \phi)$ must satisfy robustness $R \ge \frac{\phi}{1 - (\phi-1)(C-1)}$, where $\phi = \frac{1+\sqrt{5}}{2} \approx 1.618034$.
- **Guarded Dual-Threshold Eviction (GDTE):** We introduce a deterministic algorithm that maintains an optimistic threshold $\tau_{\text{opt}}(\hat{\theta})$ for predicted-optimal items and a state-dependent conservative guard $\tau_{\text{guard}}(W_t)$. GDTE employs a novel dual-tier eviction policy: speculative fallback items can be upgraded under strict net improvement ($1+\gamma$), while core items are protected by the golden ratio expansion factor $(\mu(\gamma) + \gamma)$.
- **Theoretical Bounds:** We prove that GDTE achieves $1 + w_{\max}/B$ consistency under accurate predictions, guarantees worst-case robustness $R \le \mu(\gamma) = \frac{1+\sqrt{5+4\gamma}}{2}$ under arbitrary adversarial corruption, and degrades smoothly as $1 + (\mu(\gamma)-1)\eta$.
- **Line-Rate Algorithm Engineering:** We prove an $O(\log n)$ per-arrival data structure bound and benchmark our implementation in-process via hardware performance counters (`QueryPerformanceCounter`), demonstrating a mean per-item servicing latency of $8.741~\mu\text{s}$ (95th percentile: $10.475~\mu\text{s}$).

### Suitability for *The Computer Journal* (Section A)
Section A focuses on the theoretical foundations of computer science, design and analysis of algorithms, discrete optimization, and algorithmic systems. Because our paper provides deductive mathematical proofs, a matching adversarial lower bound, and line-rate algorithm engineering, it directly addresses the core readership of *The Computer Journal*.

### Mandatory Declarations
- **Publishing Route:** Standard Subscription Publication Route (Verified $0.00 mandatory author publication fees / Zero APC).
- **Originality:** This manuscript is an original work that has not been published previously and is not under consideration for publication elsewhere.
- **Funding:** No external funding was received for this research.
- **Competing Interests:** The author declares that they have no competing financial or non-financial interests.
- **Data and Code Availability:** All source code, test suites, trace generators, and benchmark scripts are maintained and reproducible in the project repository.

Thank you for your time, consideration, and editorial guidance.

Sincerely,

**Rajveersinh Vishal Pardeshi**  
Independent Researcher  
Email: `rajveer28dec@gmail.com`  
ORCID: `https://orcid.org/0009-0004-7838-4064`
