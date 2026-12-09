import pytest
from app.retry import retry

def test_call_count_on_failure():
    calls = []
    @retry(attempts=4)
    def broken():
        calls.append(1)
        raise ValueError("x")
    with pytest.raises(ValueError):
        broken()
    assert len(calls) == 4

def test_other_exceptions_not_retried():
    calls = []
    @retry(attempts=3, exceptions=(IOError,))
    def bad():
        calls.append(1)
        raise KeyError("k")
    with pytest.raises(KeyError):
        bad()
    assert len(calls) == 1
