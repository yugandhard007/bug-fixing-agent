from datetime import datetime, timedelta, timezone

from app.cron import next_run

UTC = timezone.utc
IST = timezone(timedelta(hours=5, minutes=30))


def test_aware_input_converted_to_utc():
    out = next_run(datetime(2026, 1, 1, 15, 30, tzinfo=IST), 30)
    assert out == datetime(2026, 1, 1, 10, 30, tzinfo=UTC)
    assert out.utcoffset() == timedelta(0)


def test_naive_is_utc():
    out = next_run(datetime(2026, 1, 1, 9, 0), 15)
    assert out == datetime(2026, 1, 1, 9, 15, tzinfo=UTC) and out.tzinfo is not None
