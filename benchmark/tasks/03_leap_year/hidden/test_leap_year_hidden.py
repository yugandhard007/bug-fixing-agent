from app.calendar_utils import is_leap_year

def test_centuries():
    assert not is_leap_year(1900)
    assert not is_leap_year(2100)
    assert is_leap_year(1600)
    assert is_leap_year(2400)
