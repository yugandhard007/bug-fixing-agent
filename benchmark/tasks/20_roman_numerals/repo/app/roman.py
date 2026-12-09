VALUES = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}


def roman_to_int(s):
    s = s.upper()
    total = 0
    for ch in s:
        if ch not in VALUES:
            raise ValueError(f"bad numeral {ch!r}")
        total += VALUES[ch]
    return total
