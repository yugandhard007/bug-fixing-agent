from .tax import tax_for


def invoice_total(lines):
    """lines: list of (net_amount, tax_category). Returns gross total."""
    net = sum(amount for amount, _ in lines)
    tax = sum(tax_for(amount, cat) for amount, cat in lines)
    return round(net + tax, 2)
