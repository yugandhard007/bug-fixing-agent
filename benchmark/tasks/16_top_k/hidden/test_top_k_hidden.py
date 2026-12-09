from app.leaderboard import top_k

def test_ties_by_name():
    assert top_k({"zed": 3, "amy": 3, "max": 1}, 3) == [("amy", 3), ("zed", 3), ("max", 1)]

def test_k_larger():
    assert top_k({"a": 1}, 5) == [("a", 1)]
