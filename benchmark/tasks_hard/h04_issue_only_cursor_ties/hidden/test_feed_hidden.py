from app.feed import page


def walk(items, limit):
    seen, cur = [], None
    for _ in range(100):
        batch, cur = page(items, limit, cur)
        seen += [it["id"] for it in batch]
        if cur is None:
            return seen
    raise AssertionError("did not terminate")


def test_ties_across_pages():
    items = [{"id": i, "score": s} for i, s in enumerate([5, 5, 5, 5, 3, 3, 3, 1])]
    for limit in (1, 2, 3, 5):
        assert walk(items, limit) == list(range(8))


def test_all_same_score():
    items = [{"id": i, "score": 7} for i in range(10)]
    assert walk(items, 4) == list(range(10))
