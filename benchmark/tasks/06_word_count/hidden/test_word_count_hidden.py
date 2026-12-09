from app.text import word_counts

def test_tabs_and_punctuation():
    c = word_counts("Hello,\tHELLO!  hello?")
    assert c["hello"] == 3
    assert len(c) == 1

def test_empty():
    assert sum(word_counts("   ").values()) == 0
