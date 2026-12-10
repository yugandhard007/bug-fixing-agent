from app.upload import upload, verify


def test_exact_multiple():
    assert verify(b"a" * 8, chunk_size=4)


def test_partial_last_chunk():
    assert verify(b"hello world", chunk_size=4)
    assert upload(b"hello world", chunk_size=4)[0] == 3
