"""
Complexity analyzer for empirical performance evaluation.

This module provides utilities to empirically measure the time complexity
of algorithms by fitting elapsed times across varying input sizes to an
O(N^b) model, resolving the exact theoretical vs empirical divergence.
"""

import numpy as np
from scipy.optimize import curve_fit
from typing import Tuple

def power_law(x: np.ndarray, a: float, b: float) -> np.ndarray:
    """
    y = a * x^b
    Used to fit execution time to an O(N^b) model.
    """
    return a * np.power(x, b)

def fit_power_law_complexity(n_values: list, time_values: list) -> Tuple[float, float, float]:
    """
    Fits the provided execution times to an O(N^b) power-law function.

    Args:
        n_values: List of input sizes (e.g., number of items).
        time_values: List of corresponding execution times in seconds.

    Returns:
        (a, b, r_squared) where execution time T(N) = a * N^b.
    """
    x = np.array(n_values, dtype=float)
    y = np.array(time_values, dtype=float)

    # Avoid zero issues in power law
    mask = (x > 0) & (y > 0)
    x = x[mask]
    y = y[mask]

    if len(x) < 3:
        raise ValueError("Need at least 3 data points to fit complexity model.")

    # Initial guess: linear O(N)
    popt, _ = curve_fit(power_law, x, y, p0=(1e-6, 1.0))
    a, b = popt

    # Calculate R^2 to measure goodness of fit
    y_pred = power_law(x, a, b)
    ss_res = np.sum((y - y_pred) ** 2)
    ss_tot = np.sum((y - np.mean(y)) ** 2)

    # if ss_tot is zero, perfectly flat (not expected, but prevent division by zero)
    r_squared = 1.0 - (ss_res / ss_tot) if ss_tot > 0 else 0.0

    return a, b, r_squared
