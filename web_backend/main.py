from fastapi import FastAPI, WebSocket
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
import os
import socket
import asyncio

app = FastAPI()

# Mount the frontend directory
frontend_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
app.mount("/static", StaticFiles(directory=frontend_path), name="static")

@app.get("/")
def home():
    with open(os.path.join(frontend_path, "index.html"), "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()

    # connect to TCP chat server
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect(("localhost", 5000))
    sock.setblocking(False)

    loop = asyncio.get_event_loop()

    async def tcp_to_ws():
        """Receive from socket server → send to browser"""
        while True:
            try:
                data = await loop.sock_recv(sock, 4096)
                if not data:
                    break
                await websocket.send_text(data.decode())
            except:
                break

    async def ws_to_tcp():
        """Receive from browser → send to socket server"""
        while True:
            try:
                data = await websocket.receive_text()
                await loop.sock_sendall(sock, data.encode())
            except:
                break

    await asyncio.gather(
        tcp_to_ws(),
        ws_to_tcp()
    )

    sock.close()
