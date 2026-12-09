from app.config import load_user_config, DEFAULTS

def test_defaults_untouched():
    a = load_user_config({"theme": "dark"})
    a["editor"]["wrap"] = True
    b = load_user_config({})
    assert b["editor"]["wrap"] is False
    assert DEFAULTS["editor"]["wrap"] is False

def test_nested_override():
    assert load_user_config({"editor": {"tab_size": "2"}})["editor"] == {"tab_size": 2, "wrap": False}
