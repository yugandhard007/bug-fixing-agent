from app.repo import UserRepo
from app.service import UserService


def test_email_index_updated():
    repo = UserRepo()
    repo.save({"id": 1, "email": "a@x.com"})
    repo.save({"id": 2, "email": "b@x.com"})
    svc = UserService(repo)
    assert svc.find_by_email("a@x.com")["id"] == 1
    svc.change_email(1, "a2@x.com")
    assert svc.find_by_email("a@x.com") is None
    assert svc.find_by_email("a2@x.com")["id"] == 1
    assert svc.get(1)["email"] == "a2@x.com"
    assert svc.find_by_email("b@x.com")["id"] == 2
