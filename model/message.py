import time
from datetime import datetime


class Message:
    def __init__(self, sender, receiver, text):
        self.sender = sender
        self.receiver = receiver
        self.text = text
        self.timestamp = time.time()

    def formatted_time(self):
        return datetime.fromtimestamp(self.timestamp).strftime("%H:%M:%S")
