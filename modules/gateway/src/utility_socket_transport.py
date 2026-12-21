"""Gateway utility: stateless length-prefixed JSON socket command helper."""

from __future__ import annotations

import json
import socket
import struct
from typing import Any

from .taxonomy_gateway_constant import DEFAULT_TIMEOUT, MAX_MESSAGE_SIZE


def send_socket_command(
    command: str,
    params: dict[str, Any],
    *,
    host: str = "localhost",
    port: int = 9876,
    timeout: float = DEFAULT_TIMEOUT,
) -> dict[str, Any]:
    """Send a single length-prefixed JSON command to the Blender addon TCP server."""
    payload = json.dumps({"command": command, "params": params}).encode("utf-8")
    frame = struct.pack(">I", len(payload)) + payload
    with socket.create_connection((host, port), timeout=timeout) as sock:
        sock.settimeout(timeout)
        sock.sendall(frame)
        header = _recv_exact(sock, 4)
        msg_len = struct.unpack(">I", header)[0]
        if msg_len > MAX_MESSAGE_SIZE:
            raise ValueError(f"Response too large: {msg_len} bytes")
        body = _recv_exact(sock, msg_len)
    result = json.loads(body.decode("utf-8"))
    return result if isinstance(result, dict) else {"status": "success", "result": result}


def _recv_exact(sock: socket.socket, n: int) -> bytes:
    data = b""
    while len(data) < n:
        chunk = sock.recv(n - len(data))
        if not chunk:
            raise ConnectionError("Connection closed prematurely")
        data += chunk
    return data
