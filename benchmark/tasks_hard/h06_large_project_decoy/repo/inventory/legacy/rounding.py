"""Deprecated helpers kept for the old CSV exporter. Do not use in new code."""
from decimal import ROUND_HALF_UP, Decimal


def round_half_up(x, places=0):
    q = Decimal(1).scaleb(-places)
    return float(Decimal(str(x)).quantize(q, rounding=ROUND_HALF_UP))
