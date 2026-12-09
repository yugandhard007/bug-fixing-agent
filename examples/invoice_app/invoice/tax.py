RATES = {"standard": 18, "reduced": 5, "zero": 0}


def tax_for(amount, category="standard"):
    """Tax on a net amount, rounded to cents."""
    rate = RATES[category]
    return round(amount * rate // 100, 2)
