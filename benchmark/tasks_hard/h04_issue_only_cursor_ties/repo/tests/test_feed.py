from app.feed import page

ITEMS = [{"id": i, "score": 100 - i} for i in range(7)]


def test_first_page():
    batch, cur = page(ITEMS, 3)
    assert [it["id"] for it in batch] == [0, 1, 2]
    assert cur is not None


def test_walk_distinct_scores():
    seen, cur = [], None
    while True:
        batch, cur = page(ITEMS, 3, cur)
        seen += [it["id"] for it in batch]
        if cur is None:
            break
    assert seen == list(range(7))
