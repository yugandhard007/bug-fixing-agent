from app.ledger import is_balanced

def test_cents():
    entries = [("debit", 0.1), ("debit", 0.2), ("credit", 0.3)]
    assert is_balanced(entries)

def test_unbalanced():
    assert not is_balanced([("debit", 1.0), ("credit", 0.99)])
