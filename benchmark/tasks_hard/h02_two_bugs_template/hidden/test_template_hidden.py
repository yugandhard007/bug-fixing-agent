import pytest
from app.template import render


def test_digits_and_case():
    assert render("{{ Item2 }}-{{x_1}}", {"Item2": "a", "x_1": "b"}) == "a-b"


def test_missing_raises():
    with pytest.raises(KeyError):
        render("{{ nope }}", {})


def test_escape_next_to_field():
    assert render(r"\{{a}} {{a}}", {"a": 1}) == "{{a}} 1"
