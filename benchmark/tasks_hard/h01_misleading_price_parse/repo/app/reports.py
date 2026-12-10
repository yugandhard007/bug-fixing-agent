from collections import defaultdict


def revenue(orders):
    total = 0
    for o in orders:
        total += o["qty"] * o["unit_price"]
    return round(total, 2)


def revenue_by_sku(orders):
    out = defaultdict(float)
    for o in orders:
        out[o["sku"]] += o["qty"] * o["unit_price"]
    return {k: round(v, 2) for k, v in out.items()}
