from app.stats import moving_average

def test_window_one():
    assert moving_average([5, 6, 7], 1) == [5.0, 6.0, 7.0]

def test_window_too_large():
    assert moving_average([1, 2], 3) == []
