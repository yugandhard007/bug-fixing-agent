import pytest
from app.duration import parse_duration

def test_single_digit():
    assert parse_duration("1h30m") == 5400

def test_multi_digit():
    assert parse_duration("12h") == 43200

def test_bad():
    with pytest.raises(ValueError):
        parse_duration("abc")
