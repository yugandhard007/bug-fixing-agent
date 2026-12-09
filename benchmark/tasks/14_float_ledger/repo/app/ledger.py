def is_balanced(entries):
    """entries: list of (kind, amount) where kind is 'debit' or 'credit'."""
    debits = sum(a for k, a in entries if k == "debit")
    credits = sum(a for k, a in entries if k == "credit")
    return debits == credits
