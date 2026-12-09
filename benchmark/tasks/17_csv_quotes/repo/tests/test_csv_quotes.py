from app.importer import parse_rows

def test_simple():
    assert parse_rows("name,city\nann,Pune\n") == [{"name": "ann", "city": "Pune"}]

def test_quoted_comma():
    rows = parse_rows('name,city,zip\nbob,"Portland, OR",97201\n')
    assert rows[0]["city"] == "Portland, OR"
    assert rows[0]["zip"] == "97201"
