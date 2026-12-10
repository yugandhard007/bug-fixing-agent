from app.text import slugify


def test_ascii():
    assert slugify("Hello, World!") == "hello-world"


def test_max_len():
    assert slugify("a " * 50, max_len=7) == "a-a-a-a"
