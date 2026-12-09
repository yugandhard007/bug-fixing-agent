from app.search import binary_search

def test_large():
    arr = list(range(0, 1000, 3))
    for i, v in enumerate(arr):
        assert binary_search(arr, v) == i
    assert binary_search(arr, 1) == -1

def test_edges():
    assert binary_search([], 1) == -1
    assert binary_search([2], 2) == 0
