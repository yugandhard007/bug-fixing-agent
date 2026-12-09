from app.intervals import merge_intervals

def test_overlap():
    assert merge_intervals([(1, 4), (2, 6)]) == [(1, 6)]

def test_touching():
    assert merge_intervals([(3, 5), (1, 3)]) == [(1, 5)]
