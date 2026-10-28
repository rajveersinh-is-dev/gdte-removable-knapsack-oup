import pytest
from src.models import Item
from src.baselines import GreedyNoEviction, IwamaTaketomiRemovable, StaticThreshold, FIFOEviction

def test_greedy_no_eviction():
    alg = GreedyNoEviction(capacity=10.0)
    item1 = Item(1, 6.0, 6.0)
    item2 = Item(2, 5.0, 5.0)
    item3 = Item(3, 4.0, 4.0)

    assert alg.process_item(item1) is True
    assert alg.process_item(item2) is False
    assert alg.process_item(item3) is True
    assert alg.state.current_weight == 10.0

def test_iwama_taketomi():
    alg = IwamaTaketomiRemovable(capacity=10.0, gamma=0.0)
    item1 = Item(1, 6.0, 6.0)
    item2 = Item(2, 6.0, 6.0)
    item3 = Item(3, 6.0, 100.0) # Very high value

    assert alg.process_item(item1) is True
    assert alg.process_item(item2) is False
    assert alg.process_item(item3) is True
    assert len(alg.state.items) == 1
    assert alg.state.items[0].item_id == 3

def test_static_threshold():
    alg = StaticThreshold(capacity=10.0, predicted_theta=2.0)
    item1 = Item(1, 5.0, 5.0) # density 1.0 < 2.0 -> False
    item2 = Item(2, 5.0, 15.0) # density 3.0 >= 2.0 -> True

    assert alg.process_item(item1) is False
    assert alg.process_item(item2) is True
    assert alg.state.current_weight == 5.0
    assert alg.state.items[0].item_id == 2

def test_fifo_eviction():
    alg = FIFOEviction(capacity=10.0)
    item1 = Item(1, 6.0, 6.0)
    item2 = Item(2, 6.0, 6.0)
    item3 = Item(3, 6.0, 6.0)

    assert alg.process_item(item1) is True
    assert alg.process_item(item2) is True
    assert alg.state.items[0].item_id == 2
    assert len(alg.state.items) == 1

    assert alg.process_item(item3) is True
    assert alg.state.items[0].item_id == 3
    assert len(alg.state.items) == 1

def test_process_sequence():
    items = [Item(1, 6.0, 6.0), Item(2, 5.0, 5.0), Item(3, 4.0, 4.0)]
    alg1 = GreedyNoEviction(capacity=10.0)
    alg1.process_sequence(items)
    assert alg1.state.current_weight == 10.0

    alg2 = IwamaTaketomiRemovable(capacity=10.0)
    alg2.process_sequence(items)

    alg3 = StaticThreshold(capacity=10.0, predicted_theta=0.5)
    alg3.process_sequence(items)

    alg4 = FIFOEviction(capacity=10.0)
    alg4.process_sequence(items)
