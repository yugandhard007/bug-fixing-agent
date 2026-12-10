from .parsers import parse_price


def load_orders(rows):
    """rows: dicts with 'sku', 'qty' and 'price' as text (from a CSV export)."""
    return [
        {"sku": r["sku"], "qty": int(r["qty"]), "unit_price": parse_price(r["price"])}
        for r in rows
    ]
