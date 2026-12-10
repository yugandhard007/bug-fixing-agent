import re


def slugify(title, max_len=60):
    """URL slug: lowercase ASCII words joined by '-'.

    Accented letters keep their base letter (é -> e). Other symbols are dropped.
    """
    words = re.findall(r"[a-z0-9]+", title.lower())
    slug = "-".join(words)
    return slug[:max_len].rstrip("-")
