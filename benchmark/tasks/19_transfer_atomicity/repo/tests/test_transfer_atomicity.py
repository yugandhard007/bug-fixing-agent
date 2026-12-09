import pytest
from app.bank import Bank
from app.accounts import InsufficientFunds

def test_transfer():
    bank = Bank(); bank.open("a", 100); bank.open("b", 0)
    bank.transfer("a", "b", 40)
    assert bank.accounts["b"].balance == 40

def test_failed_transfer_changes_nothing():
    bank = Bank(); bank.open("a", 10); bank.open("b", 5)
    with pytest.raises(InsufficientFunds):
        bank.transfer("a", "b", 50)
    assert bank.accounts["b"].balance == 5
    assert bank.total() == 15
