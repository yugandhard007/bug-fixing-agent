from app.ledger import is_balanced

def test_many_small():
    entries = [("debit", 0.01)] * 1000 + [("credit", 10.0)]
    assert is_balanced(entries)

def test_off_by_cent():
    assert not is_balanced([("debit", 10.0), ("credit", 10.01)])
