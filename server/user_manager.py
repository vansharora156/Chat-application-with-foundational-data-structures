from model.user import User


class UserManager:
    def __init__(self):
        self.users = {}

    def register(self, username, password):
        if username in self.users:
            return False
        self.users[username] = User(username, password)
        return True

    def login(self, username, password):
        user = self.users.get(username)
        if not user:
            return False
        return user.password == password
