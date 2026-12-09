import pytest
from app.bank import Bank

def test_invalid_amount_changes_nothing():
    bank = Bank(); bank.open("a", 10); bank.open("b", 5)
    with pytest.raises(ValueError):
        bank.transfer("a", "b", -3)
    assert bank.total() == 15 and bank.log == []

def test_conservation():
    bank = Bank(); bank.open("a", 100); bank.open("b", 0)
    for _ in range(5):
        bank.transfer("a", "b", 10)
    assert bank.total() == 100 and len(bank.log) == 5
