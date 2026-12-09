import pytest
from app.discounts import apply_discount

def test_discount_values():
    assert apply_discount(80.0, 25) == 60.0
    assert apply_discount(19.99, 100) == 0.0

def test_bounds():
    with pytest.raises(ValueError):
        apply_discount(10, 120)
