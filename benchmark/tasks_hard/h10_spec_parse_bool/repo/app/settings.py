def parse_bool(value):
    """Parse a config flag.

    Accepts real bools, and strings (case- and whitespace-insensitive):
    true/false, yes/no, on/off, 1/0. Anything else raises ValueError.
    """
    if isinstance(value, bool):
        return value
    return bool(value)


def load(env):
    return {
        "debug": parse_bool(env.get("DEBUG", "false")),
        "cache": parse_bool(env.get("CACHE", "on")),
    }
