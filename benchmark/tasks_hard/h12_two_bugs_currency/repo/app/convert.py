from decimal import ROUND_HALF_UP, Decimal

from .rates import rate


def convert(amount, src, dst):
    """Convert `amount` of `src` into `dst`, rounded to cents (half up)."""
    r = Decimal(str(round(rate(src, dst), 2)))
    return float((Decimal(str(amount)) * r).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
