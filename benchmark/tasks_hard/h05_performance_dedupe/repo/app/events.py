def dedupe(events):
    """Drop repeated events (same 'id'), keeping the first one and the original order."""
    seen = []
    out = []
    for e in events:
        if e["id"] not in seen:
            seen.append(e["id"])
            out.append(e)
    return out
