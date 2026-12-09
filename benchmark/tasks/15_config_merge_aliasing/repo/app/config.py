DEFAULTS = {"theme": "light", "editor": {"tab_size": 4, "wrap": False}}


def merge(base, override):
    """Deep-merge override into a copy of base. Neither input is modified."""
    result = dict(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = merge(result[key], value)
        else:
            result[key] = value
    return result


def load_user_config(user_settings):
    cfg = merge(DEFAULTS, user_settings)
    cfg["editor"]["tab_size"] = int(cfg["editor"]["tab_size"])
    return cfg
