import pytest
from fractions import Fraction
from src.vector_exact_models import ExactVectorItem
from src.vector_exact_dynamic_gdte import ExactVectorShadowEnsembleGDTE

def test_exact_vector_shadow_ensemble_basic():
    items = [
        ExactVectorItem(1, [Fraction(1, 2), Fraction(1, 4)], Fraction(10)),
        ExactVectorItem(2, [Fraction(1, 4), Fraction(1, 2)], Fraction(10)),
        ExactVectorItem(3, [Fraction(1, 2), Fraction(1, 2)], Fraction(1))
    ]

    duals1 = [Fraction(1), Fraction(1)]
    duals2 = [Fraction(10), Fraction(10)]

    ensemble = ExactVectorShadowEnsembleGDTE(
        capacities=[Fraction(1), Fraction(1)],
        dual_candidates=[duals1, duals2]
    )

    state = ensemble.process_sequence(items)

    assert len(state.items) == 2
    assert state.items[0].item_id == 1
    assert state.items[1].item_id == 2
