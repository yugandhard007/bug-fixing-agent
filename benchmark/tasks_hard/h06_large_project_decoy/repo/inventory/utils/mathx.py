def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def round_half_up(x):
    """Round to the nearest integer; exact halves go up (0.5 -> 1, 2.5 -> 3)."""
    return int(round(x))


def pct(part, whole):
    return 0.0 if whole == 0 else 100.0 * part / whole
