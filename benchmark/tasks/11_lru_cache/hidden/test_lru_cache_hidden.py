from app.cache import LRUCache

def test_put_updates():
    c = LRUCache(2)
    c.put("a", 1); c.put("b", 2); c.put("a", 10); c.put("c", 3)
    assert c.get("a") == 10 and c.get("b") is None and len(c) == 2

def test_capacity_one():
    c = LRUCache(1)
    c.put(1, 1); c.get(1); c.put(2, 2)
    assert c.get(1) is None and c.get(2) == 2
