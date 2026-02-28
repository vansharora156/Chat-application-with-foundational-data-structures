import socket
import threading
from server.user_manager import UserManager
from server.message_manager import MessageManager
from server.client_handler import ClientHandler


class ChatServer:

    def __init__(self):
        self.user_manager = UserManager()
        self.message_manager = MessageManager()
        self.online_users = {}

    def start(self):
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.bind(("localhost", 5000))
        server_socket.listen()

        print("Chat server running on port 5000")

        while True:
            client_socket, _ = server_socket.accept()
            handler = ClientHandler(
                client_socket,
                self.user_manager,
                self.message_manager,
                self.online_users
            )
            threading.Thread(target=handler.run).start()


if __name__ == "__main__":
    ChatServer().start()
