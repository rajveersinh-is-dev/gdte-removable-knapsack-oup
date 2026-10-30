import pytest
from fractions import Fraction
from src.exact_models import ExactItem
from src.exact_baselines import ExactGreedyNoEviction, ExactIwamaTaketomiRemovable, ExactStaticThreshold, ExactFIFOEviction

def test_exact_greedy_no_eviction():
    alg = ExactGreedyNoEviction(capacity=Fraction(10))
    item1 = ExactItem(1, Fraction(6), Fraction(6))
    item2 = ExactItem(2, Fraction(5), Fraction(5))
    item3 = ExactItem(3, Fraction(4), Fraction(4))

    assert alg.process_item(item1) is True
    assert alg.process_item(item2) is False
    assert alg.process_item(item3) is True
    assert alg.state.current_weight == Fraction(10)

def test_exact_iwama_taketomi():
    alg = ExactIwamaTaketomiRemovable(capacity=Fraction(10), gamma=Fraction(0))
    item1 = ExactItem(1, Fraction(6), Fraction(6))
    item2 = ExactItem(2, Fraction(6), Fraction(6))
    item3 = ExactItem(3, Fraction(6), Fraction(100)) # Very high value

    assert alg.process_item(item1) is True
    assert alg.process_item(item2) is False
    assert alg.process_item(item3) is True
    assert len(alg.state.items) == 1
    assert alg.state.items[0].item_id == 3

def test_exact_static_threshold():
    alg = ExactStaticThreshold(capacity=Fraction(10), predicted_theta=Fraction(2))
    item1 = ExactItem(1, Fraction(5), Fraction(5)) # density 1 < 2 -> False
    item2 = ExactItem(2, Fraction(5), Fraction(15)) # density 3 >= 2 -> True

    assert alg.process_item(item1) is False
    assert alg.process_item(item2) is True
    assert alg.state.current_weight == Fraction(5)
    assert alg.state.items[0].item_id == 2

def test_exact_fifo_eviction():
    alg = ExactFIFOEviction(capacity=Fraction(10))
    item1 = ExactItem(1, Fraction(6), Fraction(6))
    item2 = ExactItem(2, Fraction(6), Fraction(6))
    item3 = ExactItem(3, Fraction(6), Fraction(6))

    assert alg.process_item(item1) is True
    assert alg.process_item(item2) is True
    assert alg.state.items[0].item_id == 2
    assert len(alg.state.items) == 1

    assert alg.process_item(item3) is True
    assert alg.state.items[0].item_id == 3
    assert len(alg.state.items) == 1
