from app.repo import UserRepo
from app.service import UserService


def make():
    repo = UserRepo()
    repo.save({"id": 1, "email": "a@x.com", "name": "Ann"})
    return UserService(repo)


def test_get_after_change():
    svc = make()
    assert svc.get(1)["email"] == "a@x.com"
    svc.change_email(1, "ann@new.com")
    assert svc.get(1)["email"] == "ann@new.com"
