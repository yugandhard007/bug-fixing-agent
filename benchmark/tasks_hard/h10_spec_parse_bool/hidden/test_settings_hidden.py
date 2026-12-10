import pytest
from app.settings import parse_bool


@pytest.mark.parametrize("text,expected", [
    ("true", True), ("FALSE", False), (" Yes ", True), ("no", False),
    ("on", True), ("Off", False), ("1", True), ("0", False), (True, True), (False, False),
])
def test_values(text, expected):
    assert parse_bool(text) is expected


@pytest.mark.parametrize("bad", ["maybe", "", "2", "tru"])
def test_invalid(bad):
    with pytest.raises(ValueError):
        parse_bool(bad)
