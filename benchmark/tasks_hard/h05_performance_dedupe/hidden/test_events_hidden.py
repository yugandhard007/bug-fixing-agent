from app.events import dedupe


def test_order_and_types():
    ev = [{"id": "b"}, {"id": 3}, {"id": "b", "x": 1}, {"id": (1, 2)}, {"id": 3}]
    assert dedupe(ev) == [{"id": "b"}, {"id": 3}, {"id": (1, 2)}]


def test_empty():
    assert dedupe([]) == []
