from app.template import render


def test_simple():
    assert render("Hi {{ name }}!", {"name": "Ann"}) == "Hi Ann!"


def test_underscore_names():
    assert render("Dear {{ first_name }}", {"first_name": "Bo"}) == "Dear Bo"


def test_escaped_literal():
    assert render(r"Use \{{ name }} in templates", {"name": "X"}) == "Use {{ name }} in templates"
