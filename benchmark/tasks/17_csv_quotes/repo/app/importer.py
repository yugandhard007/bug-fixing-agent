def parse_rows(text):
    """Parse CSV text with a header row into a list of dicts."""
    lines = [l for l in text.splitlines() if l.strip()]
    header = lines[0].split(",")
    rows = []
    for line in lines[1:]:
        rows.append(dict(zip(header, line.split(","))))
    return rows
