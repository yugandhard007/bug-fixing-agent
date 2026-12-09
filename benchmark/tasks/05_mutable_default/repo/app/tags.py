def add_tag(tag, tags=[]):
    """Return the tag list with `tag` appended (no duplicates)."""
    if tag not in tags:
        tags.append(tag)
    return tags
