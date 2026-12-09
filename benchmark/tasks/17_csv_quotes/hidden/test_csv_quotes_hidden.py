from app.importer import parse_rows

def test_escaped_quotes_and_blank_lines():
    text = 'id,note\n1,"said ""hi"""\n\n2,plain\n'
    assert parse_rows(text) == [{"id": "1", "note": 'said "hi"'}, {"id": "2", "note": "plain"}]
