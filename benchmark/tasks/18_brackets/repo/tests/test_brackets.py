from app.brackets import is_balanced

def test_balanced():
    assert is_balanced("a(b[c]{d})")

def test_unclosed():
    assert not is_balanced("(()")
