from collections import Counter


def word_counts(text):
    words = [w.strip(".,!?;:") for w in text.split(" ")]
    return Counter(w for w in words if w)
