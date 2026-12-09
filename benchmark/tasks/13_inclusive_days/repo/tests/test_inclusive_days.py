from datetime import date
from app.booking import rental_cost, days_inclusive

def test_three_days():
    assert days_inclusive(date(2026, 3, 2), date(2026, 3, 4)) == 3

def test_cost():
    assert rental_cost(date(2026, 1, 1), date(2026, 1, 1), 40.0) == 40.0
