# US dollars per 1 unit of each currency
USD_PER = {"USD": 1.0, "EUR": 1.08, "GBP": 1.27, "INR": 0.012}


def rate(src, dst):
    """How many units of `dst` you get for 1 unit of `src`."""
    return USD_PER[dst] / USD_PER[src]
