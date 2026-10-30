import pytest
import numpy as np
from src.complexity_analyzer import fit_power_law_complexity

def test_fit_linear_complexity():
    # Synthetic linear data: T(N) = 2e-4 * N^1.0
    n_values = [10, 50, 100, 500, 1000]
    time_values = [2e-4 * n for n in n_values]

    a, b, r_squared = fit_power_law_complexity(n_values, time_values)

    assert r_squared > 0.99
    assert pytest.approx(b, abs=1e-2) == 1.0

def test_fit_quadratic_complexity():
    # Synthetic quadratic data: T(N) = 5e-6 * N^2.0
    n_values = [10, 20, 30, 40, 50]
    time_values = [5e-6 * (n ** 2) for n in n_values]

    a, b, r_squared = fit_power_law_complexity(n_values, time_values)

    assert r_squared > 0.99
    assert pytest.approx(b, abs=1e-2) == 2.0

def test_insufficient_data():
    with pytest.raises(ValueError):
        fit_power_law_complexity([10, 20], [0.1, 0.2])
