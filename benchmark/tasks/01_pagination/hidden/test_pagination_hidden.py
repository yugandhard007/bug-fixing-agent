import pytest
from app.pagination import paginate

def test_second_page():
    assert paginate(list("abcdef"), 2, 2) == ["c", "d"]

def test_past_end():
    assert paginate([1, 2], 3, 2) == []

def test_invalid():
    with pytest.raises(ValueError):
        paginate([1], 0, 1)
