from app.text import word_counts

def test_simple():
    assert word_counts("a b a")["a"] == 2

def test_whitespace_and_case():
    c = word_counts("The cat\nsat.  The end")
    assert c["the"] == 2
    assert c["sat"] == 1
