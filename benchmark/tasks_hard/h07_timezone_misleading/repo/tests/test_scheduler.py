from datetime import datetime, timedelta, timezone

from app.scheduler import Scheduler

UTC = timezone.utc
IST = timezone(timedelta(hours=5, minutes=30))


def test_due_jobs():
    s = Scheduler()
    s.add("backup", 60, datetime(2026, 1, 1, 10, 0, tzinfo=UTC))
    s.add("report", 60, datetime(2026, 1, 1, 10, 30, tzinfo=UTC))
    assert s.due(datetime(2026, 1, 1, 11, 0, tzinfo=UTC)) == ["backup"]


def test_job_from_other_timezone():
    s = Scheduler()
    s.add("sync", 30, datetime(2026, 1, 1, 15, 30, tzinfo=IST))  # = 10:00 UTC
    assert s.due(datetime(2026, 1, 1, 10, 30, tzinfo=UTC)) == ["sync"]
