from app.leaderboard import top_k

def test_top_two():
    assert top_k({"ann": 5, "bob": 9, "cy": 7}, 2) == [("bob", 9), ("cy", 7)]
