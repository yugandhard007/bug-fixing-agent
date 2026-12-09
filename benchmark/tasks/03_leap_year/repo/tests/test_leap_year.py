from app.calendar_utils import is_leap_year, days_in_february

def test_common_cases():
    assert is_leap_year(2024)
    assert not is_leap_year(2023)

def test_century_divisible_by_400():
    assert days_in_february(2000) == 29
