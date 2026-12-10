import hashlib

from .chunks import iter_chunks


def upload(data: bytes, chunk_size: int = 4096):
    """Send data in chunks; return (n_chunks, sha256 of what was sent)."""
    h = hashlib.sha256()
    n = 0
    for chunk in iter_chunks(data, chunk_size):
        h.update(chunk)
        n += 1
    return n, h.hexdigest()


def verify(data: bytes, chunk_size: int = 4096) -> bool:
    _, digest = upload(data, chunk_size)
    return digest == hashlib.sha256(data).hexdigest()
