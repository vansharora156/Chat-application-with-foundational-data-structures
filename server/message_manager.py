from collections import deque


class MessageManager:
    def __init__(self):
        self.offline_messages = {}
        self.chat_history = {}   # username → list of messages

    def store(self, username, message):
        if username not in self.offline_messages:
            self.offline_messages[username] = deque()
        self.offline_messages[username].append(message)

    def fetch(self, username):
        return self.offline_messages.get(username, deque())

    def clear(self, username):
        if username in self.offline_messages:
            del self.offline_messages[username]

    # -------------------------
    # CHAT HISTORY
    # -------------------------
    def save_history(self, sender, receiver, message):
        self.chat_history.setdefault(sender, []).append(message)
        self.chat_history.setdefault(receiver, []).append(message)

    def get_history(self, username):
        return self.chat_history.get(username, [])
