import pytest
from datetime import date
from app.booking import days_inclusive

def test_across_month_and_leap():
    assert days_inclusive(date(2028, 2, 28), date(2028, 3, 1)) == 3

def test_reverse():
    with pytest.raises(ValueError):
        days_inclusive(date(2026, 1, 2), date(2026, 1, 1))
