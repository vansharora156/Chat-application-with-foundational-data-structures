from model.message import Message


class ClientHandler:

    def __init__(self, socket, user_manager, message_manager, online_users):
        self.socket = socket
        self.user_manager = user_manager
        self.message_manager = message_manager
        self.online_users = online_users
        self.username = None

    # =====================
    # MAIN LOOP
    # =====================
    def run(self):
        try:
            while True:
                data = self.socket.recv(4096).decode()
                if not data:
                    break

                parts = data.strip().split(" ", 2)
                command = parts[0].upper()

                if command == "REGISTER":
                    self.handle_register(parts)

                elif command == "LOGIN":
                    self.handle_login(parts)

                elif command == "SEND":
                    self.handle_send(parts)

                elif command == "VIEW":
                    self.handle_view_messages()

                elif command == "LIST":
                    self.handle_list()

                elif command == "LOGOUT":
                    self.handle_logout()
                    break

        except:
            pass

        if self.username in self.online_users:
            del self.online_users[self.username]

        self.socket.close()

    # =====================
    # REGISTER
    # =====================
    def handle_register(self, parts):
        if len(parts) < 3:
            self.socket.send(b"Usage: REGISTER username password\n")
            return

        if self.user_manager.register(parts[1], parts[2]):
            self.socket.send(b"SUCCESS REGISTER\n")
            self.broadcast_user_list()
        else:
            self.socket.send(b"ERROR REGISTER User already exists\n")

    # =====================
    # LOGIN
    # =====================
    def handle_login(self, parts):
        if len(parts) < 3:
            self.socket.send(b"Usage: LOGIN username password\n")
            return

        username, password = parts[1], parts[2]

        if self.user_manager.login(username, password):
            self.username = username
            self.online_users[username] = self.socket
            self.socket.send(b"SUCCESS LOGIN\n")
            self.broadcast_user_list()

            # Deliver offline messages
            messages = self.message_manager.fetch(username)
            for msg in messages:
                self.socket.send(
                    f"[OFFLINE | {msg.formatted_time()}] {msg.sender}: {msg.text}\n".encode()
                )
            self.message_manager.clear(username)

        else:
            self.socket.send(b"ERROR LOGIN Invalid credentials\n")

    # =====================
    # SEND MESSAGE
    # =====================
    def handle_send(self, parts):
        if not self.username:
            self.socket.send(b"Please login first\n")
            return

        if len(parts) < 3:
            self.socket.send(b"Usage: SEND receiver message\n")
            return

        receiver = parts[1]
        text = parts[2]

        message = Message(self.username, receiver, text)

        # save chat history
        self.message_manager.save_history(self.username, receiver, message)

        if receiver in self.online_users:
            try:
                self.online_users[receiver].send(
                    f"FROM {self.username} {text}\n".encode()
                )
            except:
                del self.online_users[receiver]
                self.message_manager.store(receiver, message)
                self.socket.send(b"User offline. Message stored.\n")
        else:
            self.message_manager.store(receiver, message)
            self.socket.send(b"User offline. Message stored.\n")

    # =====================
    # VIEW ALL MESSAGES
    # =====================
    def handle_view_messages(self):
        if not self.username:
            self.socket.send(b"Please login first\n")
            return

        history = self.message_manager.get_history(self.username)

        if not history:
            self.socket.send(b"No messages found.\n")
            return

        self.socket.send(b"\n----- CHAT HISTORY -----\n")

        for msg in history:
            self.socket.send(
                f"[{msg.formatted_time()}] {msg.sender} -> {msg.receiver}: {msg.text}\n".encode()
            )

        self.socket.send(b"------------------------\n")

    # =====================
    # LIST USERS
    # =====================
    def handle_list(self):
        self.broadcast_user_list()

    def broadcast_user_list(self):
        usernames = list(self.user_manager.users.keys())
        response = "USERS " + ",".join(usernames) + "\n"
        
        # Broadcast to EVERYONE online
        for username, sock in list(self.online_users.items()):
            try:
                sock.send(response.encode())
            except:
                # Remove dead connection
                if username in self.online_users:
                    del self.online_users[username]

    # =====================
    # LOGOUT
    # =====================
    def handle_logout(self):
        if self.username in self.online_users:
            del self.online_users[self.username]

        self.socket.send(b"Logged out\n")
