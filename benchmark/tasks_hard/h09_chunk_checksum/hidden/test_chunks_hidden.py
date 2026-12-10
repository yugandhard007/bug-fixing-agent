from app.chunks import iter_chunks


def test_lengths():
    assert [len(c) for c in iter_chunks(b"x" * 10, 4)] == [4, 4, 2]
    assert list(iter_chunks(b"", 4)) == []
    assert list(iter_chunks(b"ab", 5)) == [b"ab"]
