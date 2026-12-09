from app.tags import add_tag

def test_independent_calls():
    assert add_tag("a") == ["a"]
    assert add_tag("b") == ["b"]

def test_existing_list():
    assert add_tag("x", ["x", "y"]) == ["x", "y"]
