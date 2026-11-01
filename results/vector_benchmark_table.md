# Vector Knapsack Benchmark Summary

### 1. Workload Distributions

| Workload | GDTE Mean CR | Greedy CR | Static Threshold CR |
| :--- | :---: | :---: | :---: |
| Uniform | **1.118** | 1.845 | 1.101 |
| Bimodal | **1.167** | 1.800 | 1.163 |
| Pareto | **1.090** | 1.492 | 1.089 |
| Proportional | **1.059** | 1.069 | 1.184 |

### 2. Error Degradation

| Prediction Scaling | Approx $\eta$ | GDTE Mean CR |
| :---: | :---: | :---: |
| 0.1x | 0.900 | 1.215 |
| 0.5x | 0.500 | 1.218 |
| 1.0x | 0.000 | 1.122 |
| 2.0x | 0.500 | 1.215 |
| 5.0x | 0.800 | 1.215 |
| 10.0x | 0.900 | 1.215 |

### 3. Revocation Penalty

| Penalty $\gamma$ | Theoretical $\mu(\gamma)$ | Observed Max CR |
| :---: | :---: | :---: |
| 0.00 | 1.618 | 1.656 |
| 0.10 | 1.662 | 1.669 |
| 0.30 | 1.745 | 1.696 |
| 0.50 | 1.823 | 1.755 |
| 0.80 | 1.932 | 1.788 |

### 4. Latency
- Mean: 117.352 $\mu$s
- p95: 231.410 $\mu$s
