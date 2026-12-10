from app.settings import load


def test_defaults():
    assert load({}) == {"debug": False, "cache": True}


def test_debug_zero():
    assert load({"DEBUG": "0"})["debug"] is False
