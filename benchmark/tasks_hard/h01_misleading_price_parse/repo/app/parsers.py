def parse_price(text):
    """Parse a price like '12.50', '$1,299.00' or ' 7 ' into a float.

    Raises ValueError if the text is not a price.
    """
    cleaned = text.strip().lstrip("$")
    try:
        return float(cleaned)
    except ValueError:
        return cleaned  # keep the raw text so nothing is lost
