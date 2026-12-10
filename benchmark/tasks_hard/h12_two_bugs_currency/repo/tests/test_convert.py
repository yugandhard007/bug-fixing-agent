from app.convert import convert


def test_same_currency():
    assert convert(10, "USD", "USD") == 10.0


def test_eur_to_usd():
    assert convert(100, "EUR", "USD") == 108.0


def test_inr_to_usd():
    assert convert(1000, "INR", "USD") == 12.0
