from app.validator import Validator

SCHEMA = {"user": {"name": str, "age": int}, "id": int}


def test_nested_errors_reported():
    assert sorted(Validator(SCHEMA).validate({"user": {"name": 1}, "id": 2})) == [
        "$.user.age: missing", "$.user.name: expected str"]


def test_nested_valid_then_invalid():
    v = Validator(SCHEMA)
    assert v.validate({"user": {"name": "a", "age": 3}, "id": 1}) == []
    assert v.validate({"user": "x", "id": 1}) == ["$.user: expected object"]
    assert v.validate({"user": {"name": "a", "age": 3}, "id": 1}) == []
