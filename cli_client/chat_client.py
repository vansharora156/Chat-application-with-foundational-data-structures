import socket
import threading
import sys


def receive(sock):
    while True:
        try:
            data = sock.recv(4096).decode()
            if not data:
                print("\nDisconnected from server.")
                break
            print("\n" + data)
        except:
            break
    sys.exit()


def menu():
    print("\n===== CHAT APPLICATION =====")
    print("1. Register")
    print("2. Login")
    print("3. Send Message")
    print("4. Logout")
    print("5. View All Messages")
    print("6. Exit")


def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    try:
        sock.connect(("localhost", 5000))
    except:
        print("Unable to connect to server.")
        return

    threading.Thread(target=receive, args=(sock,), daemon=True).start()

    logged_in = False

    while True:
        menu()
        choice = input("Enter choice: ").strip()

        try:
            if choice == "1":
                u = input("Username: ")
                p = input("Password: ")
                sock.send(f"REGISTER {u} {p}".encode())

            elif choice == "2":
                u = input("Username: ")
                p = input("Password: ")
                sock.send(f"LOGIN {u} {p}".encode())
                logged_in = True

            elif choice == "3":
                if not logged_in:
                    print("Login first.")
                    continue

                r = input("Send to: ")
                m = input("Message: ")
                sock.send(f"SEND {r} {m}".encode())

            elif choice == "4":
                sock.send(b"LOGOUT")
                logged_in = False

            elif choice == "5":
                if not logged_in:
                    print("Login first.")
                    continue

                # 🔥 view all messages
                sock.send(b"VIEW")

            elif choice == "6":
                print("Exiting chat application...")
                sock.close()
                break

            else:
                print("Invalid choice.")

        except (BrokenPipeError, ConnectionAbortedError):
            print("Server connection lost.")
            break
        except KeyboardInterrupt:
            print("\nExiting...")
            break


if __name__ == "__main__":
    main()
