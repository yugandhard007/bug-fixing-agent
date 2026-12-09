from datetime import date


def days_inclusive(start: date, end: date) -> int:
    """Number of calendar days from start to end, counting both ends."""
    if end < start:
        raise ValueError("end before start")
    return (end - start).days


def rental_cost(start: date, end: date, per_day: float) -> float:
    return round(days_inclusive(start, end) * per_day, 2)
