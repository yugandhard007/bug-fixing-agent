class UserService:
    def __init__(self, repo):
        self.repo = repo
        self._cache = {}
        self._by_email = {}

    def get(self, user_id):
        if user_id not in self._cache:
            self._cache[user_id] = self.repo.get(user_id)
        return self._cache[user_id]

    def find_by_email(self, email):
        if email not in self._by_email:
            for u in self.repo.all():
                if u["email"] == email:
                    self._by_email[email] = u["id"]
                    break
            else:
                return None
        return self.get(self._by_email[email])

    def change_email(self, user_id, new_email):
        user = self.repo.get(user_id)
        user["email"] = new_email
        self.repo.save(user)
