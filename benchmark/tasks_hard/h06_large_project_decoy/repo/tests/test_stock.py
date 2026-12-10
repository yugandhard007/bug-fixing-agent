import pytest
from inventory.stock import Stock


def test_receive_ship():
    s = Stock(); s.receive("a", 5); s.ship("a", 2)
    assert s.level("a") == 3
    with pytest.raises(ValueError):
        s.ship("a", 10)
