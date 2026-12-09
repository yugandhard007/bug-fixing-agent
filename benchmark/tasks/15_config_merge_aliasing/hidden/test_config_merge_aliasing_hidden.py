from app.config import merge

def test_merge_does_not_mutate():
    base = {"a": {"b": [1]}, "c": 1}
    over = {"a": {"d": 2}}
    out = merge(base, over)
    out["a"]["b"].append(2)
    assert base == {"a": {"b": [1]}, "c": 1}
    assert over == {"a": {"d": 2}}
    assert out["a"]["d"] == 2
