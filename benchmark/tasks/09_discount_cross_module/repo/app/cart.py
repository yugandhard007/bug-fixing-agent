from .discounts import apply_discount


class Cart:
    def __init__(self):
        self.lines = []

    def add(self, name, price, qty=1):
        self.lines.append((name, price, qty))

    def subtotal(self):
        return round(sum(p * q for _, p, q in self.lines), 2)

    def total(self, discount_percent=0):
        return apply_discount(self.subtotal(), discount_percent)
