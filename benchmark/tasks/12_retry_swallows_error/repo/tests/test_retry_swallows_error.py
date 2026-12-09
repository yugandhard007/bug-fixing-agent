import pytest
from app.retry import retry

def test_eventual_success():
    calls = []
    @retry(attempts=3)
    def flaky():
        calls.append(1)
        if len(calls) < 3:
            raise IOError("temporary")
        return "ok"
    assert flaky() == "ok" and len(calls) == 3

def test_raises_after_last_attempt():
    @retry(attempts=2)
    def broken():
        raise IOError("down")
    with pytest.raises(IOError):
        broken()
