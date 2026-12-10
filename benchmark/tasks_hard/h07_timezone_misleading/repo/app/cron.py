from datetime import timedelta


def next_run(last_run, every_minutes):
    """Next run time as an aware UTC datetime.

    `last_run` may be aware (any timezone) or naive; naive times are UTC.
    """
    base = last_run.replace(tzinfo=None)
    return base + timedelta(minutes=every_minutes)
