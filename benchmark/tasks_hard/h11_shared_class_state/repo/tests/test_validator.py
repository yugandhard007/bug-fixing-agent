from app.validator import Validator


def test_independent_validators():
    assert Validator({"a": int}).validate({}) == ["$.a: missing"]
    assert Validator({"b": str}).validate({"b": "ok"}) == []


def test_same_validator_twice():
    v = Validator({"n": int})
    assert v.validate({"n": "x"}) == ["$.n: expected int"]
    assert v.validate({"n": 3}) == []
