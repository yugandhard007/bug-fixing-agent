def daily_demand(history):
    """Average units per day over the history (list of daily units)."""
    if not history:
        return 0.0
    return sum(history) / len(history)
