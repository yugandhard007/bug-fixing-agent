from app.text import slugify


def test_accents():
    assert slugify("Ünïcode Café") == "unicode-cafe"
    assert slugify("naïve façade, déjà vu") == "naive-facade-deja-vu"


def test_ascii_unchanged():
    assert slugify("Top 10 Tips") == "top-10-tips"
