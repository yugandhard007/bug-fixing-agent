import pytest
from app.parsers import parse_price


def test_formats():
    assert parse_price("1,299.50") == 1299.5
    assert parse_price(" $12,000 ") == 12000.0
    assert parse_price("7") == 7.0


def test_not_a_price_raises():
    with pytest.raises(ValueError):
        parse_price("call us")
