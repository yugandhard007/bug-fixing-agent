from app.lists import flatten

def test_tuples_and_empty():
    assert flatten([(1, 2), [], [[[]]], ["a", ("b",)]]) == [1, 2, "a", "b"]

def test_strings_not_split():
    assert flatten(["ab", ["cd"]]) == ["ab", "cd"]
