def paginate(items, page, size):
    """Return the items on a 1-based page."""
    if page < 1 or size < 1:
        raise ValueError("page and size must be positive")
    start = page * size
    return items[start:start + size]


def page_count(total, size):
    return (total + size - 1) // size
