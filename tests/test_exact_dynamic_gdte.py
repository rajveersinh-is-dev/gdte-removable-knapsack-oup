import pytest
from fractions import Fraction
from src.exact_models import ExactItem
from src.exact_dynamic_gdte import ExactShadowEnsembleGDTE

def test_exact_shadow_ensemble_basic():
    items = [
        ExactItem(1, Fraction(5, 10), Fraction(5)), # rho = 10
        ExactItem(2, Fraction(5, 10), Fraction(5)), # rho = 10
        ExactItem(3, Fraction(5, 10), Fraction(1))  # rho = 2
    ]
    ensemble = ExactShadowEnsembleGDTE(capacity=Fraction(1), theta_candidates=[Fraction(2), Fraction(10)])
    state = ensemble.process_sequence(items)

    # Should accept 1 and 2, reject 3
    assert len(state.items) == 2
    assert sum(it.value for it in state.items) == Fraction(10)
