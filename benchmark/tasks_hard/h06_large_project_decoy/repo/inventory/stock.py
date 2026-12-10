class Stock:
    def __init__(self):
        self.on_hand = {}

    def receive(self, sku, qty):
        self.on_hand[sku] = self.on_hand.get(sku, 0) + qty

    def ship(self, sku, qty):
        if qty > self.on_hand.get(sku, 0):
            raise ValueError("not enough stock")
        self.on_hand[sku] -= qty

    def level(self, sku):
        return self.on_hand.get(sku, 0)
