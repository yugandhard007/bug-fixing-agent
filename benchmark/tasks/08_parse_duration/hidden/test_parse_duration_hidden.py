from app.duration import parse_duration

def test_mixed():
    assert parse_duration("2h45m30s") == 2 * 3600 + 45 * 60 + 30
    assert parse_duration("90s") == 90
    assert parse_duration(" 100M ") == 6000
