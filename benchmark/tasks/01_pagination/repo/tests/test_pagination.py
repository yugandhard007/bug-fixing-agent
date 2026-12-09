from app.pagination import paginate, page_count

def test_first_page():
    assert paginate(list(range(10)), 1, 3) == [0, 1, 2]

def test_last_partial_page():
    assert paginate(list(range(10)), 4, 3) == [9]

def test_page_count():
    assert page_count(10, 3) == 4
