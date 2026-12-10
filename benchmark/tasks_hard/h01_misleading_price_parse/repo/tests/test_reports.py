from app.orders import load_orders
from app.reports import revenue, revenue_by_sku

ROWS = [
    {"sku": "pen", "qty": "3", "price": "2.50"},
    {"sku": "laptop", "qty": "2", "price": "$1,299.00"},
]


def test_small_prices():
    assert revenue(load_orders(ROWS[:1])) == 7.5


def test_revenue_with_thousands():
    assert revenue(load_orders(ROWS)) == 2605.5


def test_by_sku():
    assert revenue_by_sku(load_orders(ROWS))["laptop"] == 2598.0
