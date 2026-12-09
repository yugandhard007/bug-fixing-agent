from app.intervals import merge_intervals

def test_disjoint():
    assert merge_intervals([(1, 2), (4, 5)]) == [(1, 2), (4, 5)]

def test_chain():
    assert merge_intervals([(1, 2), (2, 3), (3, 4), (10, 11)]) == [(1, 4), (10, 11)]

def test_empty():
    assert merge_intervals([]) == []
