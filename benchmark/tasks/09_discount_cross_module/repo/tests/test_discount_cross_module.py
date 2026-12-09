from app.cart import Cart

def test_no_discount():
    c = Cart(); c.add("pen", 2.5, 4)
    assert c.total() == 10.0

def test_ten_percent():
    c = Cart(); c.add("book", 20.0); c.add("pen", 5.0, 2)
    assert c.total(10) == 27.0
