"""
Statistical verification tools using non-parametric bootstrapping.
Replaces basic mean/std reporting with rigorous 95% Confidence Intervals.
"""

import numpy as np
from typing import List, Tuple

def bootstrap_ci(data: List[float], num_resamples: int = 10000, ci_level: float = 95.0) -> Tuple[float, float, float]:
    """
    Computes the bootstrap mean and confidence interval.

    Returns:
        (mean, lower_bound, upper_bound)
    """
    if not data:
        return 0.0, 0.0, 0.0

    data_np = np.array(data)
    n = len(data_np)

    # Resample with replacement
    resampled_means = []
    for _ in range(num_resamples):
        sample = np.random.choice(data_np, size=n, replace=True)
        resampled_means.append(np.mean(sample))

    resampled_means.sort()

    alpha = (100.0 - ci_level) / 2.0
    lower = np.percentile(resampled_means, alpha)
    upper = np.percentile(resampled_means, 100.0 - alpha)

    return float(np.mean(data_np)), float(lower), float(upper)
