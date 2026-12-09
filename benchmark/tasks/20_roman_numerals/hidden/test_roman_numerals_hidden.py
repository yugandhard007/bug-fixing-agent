import pytest
from app.roman import roman_to_int

def test_more():
    assert roman_to_int("xl") == 40
    assert roman_to_int("CDXLIV") == 444
    assert roman_to_int("MMXXVI") == 2026

def test_bad():
    with pytest.raises(ValueError):
        roman_to_int("IIZ")
