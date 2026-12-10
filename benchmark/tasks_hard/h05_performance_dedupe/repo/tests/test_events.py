import time

from app.events import dedupe


def test_keeps_first():
    ev = [{"id": 1, "v": "a"}, {"id": 2, "v": "b"}, {"id": 1, "v": "c"}]
    assert dedupe(ev) == [{"id": 1, "v": "a"}, {"id": 2, "v": "b"}]


def test_fast_enough():
    ev = [{"id": i} for i in range(30_000)]
    t0 = time.perf_counter()
    assert len(dedupe(ev + ev)) == 30_000
    assert time.perf_counter() - t0 < 1.0
