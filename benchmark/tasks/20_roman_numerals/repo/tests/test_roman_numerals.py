from app.roman import roman_to_int

def test_additive():
    assert roman_to_int("XIII") == 13

def test_subtractive():
    assert roman_to_int("IV") == 4
    assert roman_to_int("MCMXCIV") == 1994
