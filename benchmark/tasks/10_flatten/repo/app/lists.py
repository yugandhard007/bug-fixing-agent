def flatten(items):
    """Flatten arbitrarily nested lists and tuples."""
    result = []
    for x in items:
        if isinstance(x, (list, tuple)):
            result.append(flatten(x))
        else:
            result.append(x)
    return result
