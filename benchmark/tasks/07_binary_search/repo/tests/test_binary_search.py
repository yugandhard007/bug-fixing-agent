from app.search import binary_search

def test_all_elements_found():
    arr = [1, 3, 5, 7, 9, 11]
    for i, v in enumerate(arr):
        assert binary_search(arr, v) == i

def test_missing():
    assert binary_search([1, 3, 5], 4) == -1
