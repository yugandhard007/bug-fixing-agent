def low_stock(stock, skus, threshold):
    return sorted(s for s in skus if stock.level(s) < threshold)
