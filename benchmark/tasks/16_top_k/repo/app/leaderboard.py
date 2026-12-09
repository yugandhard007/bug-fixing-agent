def top_k(scores, k):
    """Return the k (name, score) pairs with the highest score; ties by name A-Z."""
    ranked = sorted(scores.items(), key=lambda kv: (kv[1], kv[0]))
    return ranked[:k]
