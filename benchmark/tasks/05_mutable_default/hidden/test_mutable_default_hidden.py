from app.tags import add_tag

def test_many_independent_calls():
    for t in "pqrs":
        assert add_tag(t) == [t]

def test_appends_to_given():
    lst = ["k"]
    assert add_tag("m", lst) == ["k", "m"]
