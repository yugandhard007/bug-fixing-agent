from app.convert import convert
from app.rates import rate


def test_rates_direction():
    assert rate("EUR", "USD") == 1.08
    assert round(rate("USD", "INR"), 4) == round(1 / 0.012, 4)


def test_cross():
    assert convert(100, "GBP", "EUR") == 117.59
    assert convert(5000, "INR", "EUR") == 55.56
