FACTORS = {"g": 0.001, "kg": 1.0, "t": 1000.0}


def to_kg(amount, unit):
    return amount * FACTORS[unit]
