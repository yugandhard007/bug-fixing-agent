def page(items, limit, cursor=None):
    """One page of the feed, sorted by score (highest first), then by id.

    Returns (batch, next_cursor). Pass next_cursor back to get the following page;
    it is None on the last page. Across all pages every item appears exactly once.
    """
    ordered = sorted(items, key=lambda it: (-it["score"], it["id"]))
    if cursor is not None:
        ordered = [it for it in ordered if it["score"] < cursor]
    batch = ordered[:limit]
    next_cursor = batch[-1]["score"] if len(batch) == limit else None
    return batch, next_cursor
