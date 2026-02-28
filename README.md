# Chat Application with Foundational Data Structures

Welcome to the **Chat Application with Foundational Data Structures**! 🚀 This project is a fully functional, real-time chat application built using Python, TCP sockets, WebSockets, and a FastAPI integration, leveraging fundamental data structures to manage state seamlessly.

## 🌟 Features

- **Real-Time Messaging**: Connects a robust backend TCP Chat Server to a beautiful web-based frontend using FastAPI and WebSockets.
- **Foundational Data Structures in Action**:
  - **Dictionaries (Hash Maps)**: Used for rapid O(1) user log-in lookups inside the `UserManager` and structuring complex chat histories.
  - **Deques (Double-Ended Queues)**: Efficiently buffers and releases offline messages for users ensuring absolute FIFO order.
  - **Lists / Arrays**: Logs chronological chat histories and tracks connected client handlers.
- **Multiple Interfaces**: 
  - **Web Frontend**: A beautiful dark-themed UI reminiscent of modern platforms, built with HTML, CSS, and Vanilla JS.
  - **CLI Client**: A feature-rich command-line client enabling parallel console-based communication.
- **User Authentication**: Simple native register, login, and logout flows tracking and broadcasting online statuses across the pool of clients.

## 📸 Screenshots

### Login Page
![Login Page](Login%20Page.png)

### Chat Application Interface
![Chat Application Interface](Chat%20Application.png)

## 🛠️ Project Structure

- `server/`: Contains the core TCP chat server, threaded client handlers, and the data structures (managers).
- `web_backend/`: The FastAPI backend serving static files and creating a WebSocket bridge to the TCP server.
- `frontend/`: HTML, CSS, and JS files constructing the stunning user experience.
- `cli_client/`: A Python-based CLI script to chat directly from the terminal without a browser.
- `model/`: Defines foundational models like `User` and `Message`.

## 🚀 How to Run Locally

### Prerequisites
Make sure you have Python installed, then install the required packages:

```bash
pip install fastapi uvicorn websockets
```

### Step 1: Start the Core TCP Server
Open your terminal and boot up the main chat engine on port `5000`:
```bash
python -m server.chat_server
```

### Step 2: Start the Web Backend
Open a **new** terminal window and run the FastAPI interface layer (default port `8000`):
```bash
uvicorn web_backend.main:app --reload
```

### Step 3: Open the Application
Navigate to exactly `http://127.0.0.1:8000` via your web browser to access the chat UI!

*(Optional)* You can also spin up multiple CLI clients in separate terminals by running: `python -m cli_client.chat_client`

## 🤝 Contributing

Contributions, issues, and feature requests are always welcome! Feel free to check the [issues page](https://github.com/vansharora156/Chat-application-with-foundational-data-structures/issues).
