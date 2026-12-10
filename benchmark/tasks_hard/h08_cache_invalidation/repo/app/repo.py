class UserRepo:
    """In-memory store. Returns copies, like a real database would."""

    def __init__(self):
        self._rows = {}

    def save(self, user):
        self._rows[user["id"]] = dict(user)

    def get(self, user_id):
        return dict(self._rows[user_id])

    def all(self):
        return [dict(u) for u in self._rows.values()]
