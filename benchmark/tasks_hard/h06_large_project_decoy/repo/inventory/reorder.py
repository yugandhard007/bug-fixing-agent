from .config import LEAD_TIME_DAYS, SAFETY_STOCK_DAYS
from .forecast import daily_demand
from .utils.mathx import round_half_up


def reorder_qty(history, on_hand, pack_size, supplier_type="default"):
    """Units to order, in whole packs, so stock covers lead time plus safety stock.

    Partial packs are rounded half up (2.5 packs -> 3 packs).
    """
    days = LEAD_TIME_DAYS[supplier_type] + SAFETY_STOCK_DAYS
    needed = max(0.0, daily_demand(history) * days - on_hand)
    packs = round_half_up(needed / pack_size)
    return int(packs * pack_size)
