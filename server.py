"""Small standard-library HTTP + WebSocket relay for CAMERA CLUB.

Run with `py server.py`, then open http://localhost:8000. This is a local
development relay; deploy behind HTTPS/WSS and add authentication/rate limits
before exposing it publicly.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import struct
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer


HOST = "0.0.0.0"
PORT = int(os.environ.get("CAMERA_CLUB_PORT", "8000"))
GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"
LOCK = threading.RLock()
CLIENTS: dict[object, str | None] = {}
PRESENCE: dict[str, dict] = {}


def frame(payload: bytes, opcode: int = 1) -> bytes:
    head = bytearray([0x80 | opcode])
    size = len(payload)
    if size < 126:
        head.append(size)
    elif size < 65536:
        head.append(126)
        head.extend(struct.pack("!H", size))
    else:
        head.append(127)
        head.extend(struct.pack("!Q", size))
    return bytes(head) + payload


def send_json(sock, value: dict) -> None:
    sock.sendall(frame(json.dumps(value, ensure_ascii=False).encode("utf-8")))


def broadcast(value: dict, exclude=None) -> None:
    data = frame(json.dumps(value, ensure_ascii=False).encode("utf-8"))
    stale = []
    with LOCK:
        for sock in tuple(CLIENTS):
            if sock is exclude:
                continue
            try:
                sock.sendall(data)
            except OSError:
                stale.append(sock)
        for sock in stale:
            CLIENTS.pop(sock, None)


def read_exact(sock, size: int) -> bytes:
    chunks = bytearray()
    while len(chunks) < size:
        part = sock.recv(size - len(chunks))
        if not part:
            raise ConnectionError("socket closed")
        chunks.extend(part)
    return bytes(chunks)


def relay(sock) -> None:
    player_id = None
    try:
        while True:
            first, second = read_exact(sock, 1)[0], read_exact(sock, 1)[0]
            opcode, masked = first & 0x0F, bool(second & 0x80)
            length = second & 0x7F
            if length == 126:
                length = struct.unpack("!H", read_exact(sock, 2))[0]
            elif length == 127:
                length = struct.unpack("!Q", read_exact(sock, 8))[0]
            if length > 65536:
                break
            mask = read_exact(sock, 4) if masked else b""
            payload = bytearray(read_exact(sock, length))
            if masked:
                for i in range(length):
                    payload[i] ^= mask[i % 4]
            if opcode == 8:
                break
            if opcode == 9:
                sock.sendall(frame(bytes(payload), 10))
                continue
            if opcode != 1:
                continue
            try:
                message = json.loads(payload.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                continue
            if not isinstance(message, dict):
                continue
            if message.get("type") == "presence":
                raw_id = str(message.get("id", ""))[:80]
                if not raw_id:
                    continue
                player_id = raw_id
                message["name"] = str(message.get("name", "Camera Friend"))[:24]
                message["space"] = str(message.get("space", "plaza"))[:40]
                message["facing"] = str(message.get("facing", "down"))[:8]
                try:
                    message["avatar"] = max(0, min(4, int(message.get("avatar", 0))))
                except (TypeError, ValueError):
                    message["avatar"] = 0
                with LOCK:
                    CLIENTS[sock] = player_id
                    PRESENCE[player_id] = message
                broadcast(message, exclude=sock)
            elif message.get("type") in ("chat", "emote"):
                message["id"] = player_id or str(message.get("id", ""))[:80]
                message["name"] = str(message.get("name", "Camera Friend"))[:24]
                message["text"] = str(message.get("text", ""))[:240]
                message["space"] = str(message.get("space", "plaza"))[:40]
                broadcast(message, exclude=sock)
    except (ConnectionError, OSError):
        pass
    finally:
        with LOCK:
            CLIENTS.pop(sock, None)
            if player_id:
                PRESENCE.pop(player_id, None)
        if player_id:
            broadcast({"type": "leave", "id": player_id})
        try:
            sock.close()
        except OSError:
            pass


class Handler(SimpleHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_GET(self):
        if self.path.split("?", 1)[0] != "/ws":
            return super().do_GET()
        key = self.headers.get("Sec-WebSocket-Key")
        if self.headers.get("Upgrade", "").lower() != "websocket" or not key:
            self.send_error(400, "WebSocket upgrade required")
            return
        accept = base64.b64encode(hashlib.sha1((key + GUID).encode("ascii")).digest()).decode("ascii")
        self.send_response(101, "Switching Protocols")
        self.send_header("Upgrade", "websocket")
        self.send_header("Connection", "Upgrade")
        self.send_header("Sec-WebSocket-Accept", accept)
        self.end_headers()
        sock = self.connection
        with LOCK:
            CLIENTS[sock] = None
            snapshot = tuple(PRESENCE.values())
        try:
            for state in snapshot:
                send_json(sock, state)
            relay(sock)
        except OSError:
            pass

    def log_message(self, fmt, *args):
        if args and str(args[1]) not in ("200", "304"):
            super().log_message(fmt, *args)


if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"CAMERA CLUB server ready at http://localhost:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped")
    finally:
        server.server_close()
