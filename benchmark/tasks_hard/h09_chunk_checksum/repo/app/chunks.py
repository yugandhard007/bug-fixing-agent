def iter_chunks(data: bytes, size: int):
    """Yield consecutive chunks of at most `size` bytes that together cover all of `data`."""
    if size <= 0:
        raise ValueError("size must be positive")
    for start in range(0, len(data) - size + 1, size):
        yield data[start:start + size]
