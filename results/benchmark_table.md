# Empirical Benchmark Summary Table

### 1. Competitive Ratio Comparison Across Workload Distributions

| Workload Distribution | GDTE (Perfect, $\eta=0$) | GDTE (Noisy, $\eta \approx 0.3$) | GDTE (Bad, $\eta \to 1$) | Iwama-Taketomi | Static Threshold | Greedy (No Evict) | FIFO Eviction |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Uniform** | **1.063** | 1.179 | 2.460 | 1.180 | 1.048 | 1.827 | 1.962 |
| **Pareto** | **1.099** | 1.095 | 1.512 | 1.153 | 1.013 | 1.810 | 1.963 |
| **Bimodal** | **1.100** | 1.228 | 1.239 | 1.222 | 1.117 | 1.679 | 1.746 |
| **Proportional** | **1.008** | 1.036 | 1.335 | 1.008 | 1.002 | 1.008 | 1.098 |

### 2. Revocation Penalty Robustness Frontier

| Penalty $\gamma$ | Theoretical Bound $\mu(\gamma)$ | Observed Mean CR | Observed Max CR |
| :---: | :---: | :---: | :---: |
| 0.00 | 1.6180 | 1.175 | 1.326 |
| 0.05 | 1.6402 | 1.214 | 1.580 |
| 0.10 | 1.6619 | 1.237 | 1.585 |
| 0.20 | 1.7042 | 1.285 | 1.595 |
| 0.30 | 1.7450 | 1.329 | 1.605 |
| 0.50 | 1.8229 | 1.429 | 1.936 |
| 0.70 | 1.8964 | 1.455 | 1.930 |
| 0.80 | 1.9318 | 1.480 | 1.952 |

### 3. In-Process Hardware Performance Counter Profiling

- **Mean Per-Item Servicing Latency:** 8.741 $\mu$s
- **Standard Deviation:** 2.042 $\mu$s
- **50th Percentile (Median):** 8.994 $\mu$s
- **95th Percentile:** 10.475 $\mu$s
- **99th Percentile:** 15.013 $\mu$s
- **Warmup Iterations (Discarded):** 5
- **Timed Iterations:** 30 replicates $\times$ 1000 items
