# Empirical Benchmark Summary Table

### 1. Competitive Ratio Comparison Across Workload Distributions

| Workload Distribution | GDTE (Perfect, $\eta=0$) | GDTE (Noisy, $\eta \approx 0.3$) | GDTE (Bad, $\eta \to 1$) | Iwama-Taketomi | Static Threshold | Greedy (No Evict) | FIFO Eviction |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Uniform** | **1.060** | 1.177 | 1.491 | 1.180 | 1.048 | 1.827 | 1.962 |
| **Pareto** | **1.099** | 1.093 | 1.397 | 1.153 | 1.013 | 1.810 | 1.963 |
| **Bimodal** | **1.099** | 1.231 | 1.389 | 1.222 | 1.117 | 1.679 | 1.746 |
| **Proportional** | **1.008** | 1.037 | 1.290 | 1.008 | 1.002 | 1.008 | 1.098 |

### 2. Revocation Penalty Robustness Frontier

| Penalty $\gamma$ | Theoretical Bound $\mu(\gamma)$ | Observed Mean CR | Observed Max CR |
| :---: | :---: | :---: | :---: |
| 0.00 | 1.6180 | 1.246 | 1.510 |
| 0.05 | 1.6402 | 1.284 | 1.600 |
| 0.10 | 1.6619 | 1.302 | 1.605 |
| 0.20 | 1.7042 | 1.373 | 1.634 |
| 0.30 | 1.7450 | 1.409 | 1.765 |
| 0.50 | 1.8229 | 1.483 | 1.936 |
| 0.70 | 1.8964 | 1.577 | 1.940 |
| 0.80 | 1.9318 | 1.577 | 1.984 |

### 3. In-Process Hardware Performance Counter Profiling

- **Mean Per-Item Servicing Latency:** 10.594 $\mu$s
- **Standard Deviation:** 0.233 $\mu$s
- **50th Percentile (Median):** 10.538 $\mu$s
- **95th Percentile:** 10.931 $\mu$s
- **99th Percentile:** 11.279 $\mu$s
- **Warmup Iterations (Discarded):** 5
- **Timed Iterations:** 30 replicates $\times$ 1000 items
