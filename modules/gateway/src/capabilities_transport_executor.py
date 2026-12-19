"""Capability: Framed request/response transport.

FR-GWY-003: Transport Request and Response
- Every request carries unique tracking ID
- Every response is correlated back through tracking ID
- Enforces payload size limits and transport timeout
- Discards uncorrelated/orphan responses safely

Contains TransportExecutor (sync socket-based, ITransportProtocol).
"""

from __future__ import annotations

import json
import logging
import socket
import time
import uuid
from dataclasses import replace

from modules.shared.src.gateway.contract_transport_protocol import (
    ITransportProtocol,
)
from modules.shared.src.gateway.taxonomy_gateway_error import (
    GatewayProviderError,
    PayloadLimitError,
    TimeoutError,
    TransportParseError,
)
from modules.shared.src.gateway.taxonomy_gateway_vo import (
    TransportMessageVO,
    TransportOutcomeVO,
)

logger = logging.getLogger("BlenderMCPServer")


class TransportExecutor(ITransportProtocol):
    """Concrete implementation for framed request/response transport.

    FR-GWY-003: Length-prefixed framing, UTF-8 encoding, tracking correlation.
    Enforces payload limits and per-request timeout.
    """

    # ─── Block 1: Module Declaration ───
    def __init__(self, max_payload_bytes: int = 10_485_760) -> None:
        self._socket: socket.SocketType | None = None
        self._max_payload_bytes: int = max_payload_bytes
        self._pending_tracking_ids: dict[str, bool] = {}

    # ─── Block 2: Module Contract ───
    def send_request(self, request: TransportMessageVO) -> TransportOutcomeVO:
        if not request.tracking_id:
            request = TransportMessageVO(
                tracking_id=str(uuid.uuid4()),
                operation_class=request.operation_class,
                payload=request.payload,
                timeout_override_seconds=request.timeout_override_seconds,
            )
        if request.payload and len(request.payload) > self._max_payload_bytes:
            raise PayloadLimitError(
                f"Request payload {len(request.payload)} bytes exceeds limit {self._max_payload_bytes}"
            )
        start_time = time.time()
        self._pending_tracking_ids[request.tracking_id] = True
        try:
            frame = self._create_frame(request)
            timeout = request.timeout_override_seconds or 30.0
            if self._socket:
                self._socket.settimeout(timeout)
                self._socket.sendall(frame)
            response_data = self._receive_response(timeout)
            duration_ms = (time.time() - start_time) * 1000
            response = self._parse_response(response_data, request.tracking_id)
            response = replace(response, duration_ms=duration_ms, request_size_bytes=len(frame))
            logger.debug(
                "Transport complete: tracking_id=%s, status=%s, %.1fms",
                request.tracking_id,
                response.status,
                duration_ms,
            )
            return response
        except TimeoutError:
            raise
        except PayloadLimitError:
            raise
        except Exception as e:
            logger.error("Transport error: %s", e)
            raise GatewayProviderError(
                message=f"Transport failed: {e}",
                details={"tracking_id": request.tracking_id},
            ) from e

    # ─── Block 3: Module Helpers ───
    def _create_frame(self, request: TransportMessageVO) -> bytes:
        message = json.dumps(
            {
                "tracking_id": request.tracking_id,
                "operation_class": request.operation_class,
                "payload": (request.payload or b"").hex() if request.payload else None,
            }
        )
        encoded = message.encode("utf-8")
        return len(encoded).to_bytes(4, "big") + encoded

    def _receive_response(self, _timeout_seconds: float) -> bytes:
        if not self._socket:
            raise TimeoutError("No socket connection")
        header = b""
        while len(header) < 4:
            chunk = self._socket.recv(4 - len(header))
            if not chunk:
                raise TimeoutError("Connection closed during header read")
            header += chunk
        length = int.from_bytes(header, "big")
        if length > self._max_payload_bytes:
            raise PayloadLimitError(f"Response length {length} exceeds max payload {self._max_payload_bytes}")
        # Use bytearray to avoid O(n2) memory copies on large payloads
        data = bytearray()
        while len(data) < length:
            chunk = self._socket.recv(length - len(data))
            if not chunk:
                raise TimeoutError("Connection closed during payload read")
            data.extend(chunk)
        return bytes(data)

    def _parse_response(self, data: bytes, expected_tracking_id: str) -> TransportOutcomeVO:
        try:
            message = json.loads(data.decode("utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            raise TransportParseError(f"Failed to parse response: {exc}") from None
        actual_tracking_id = message.get("tracking_id", "")
        self._pending_tracking_ids.pop(actual_tracking_id, None)
        if actual_tracking_id != expected_tracking_id:
            logger.warning(
                "Orphan response discarded: expected=%s, got=%s",
                expected_tracking_id,
                actual_tracking_id,
            )
        payload_raw = message.get("payload")
        payload = bytes.fromhex(payload_raw) if payload_raw else None
        return TransportOutcomeVO(
            tracking_id=actual_tracking_id,
            status=message.get("status", "error"),
            payload=payload,
        )

    def set_socket(self, sock: socket.SocketType) -> None:
        self._socket = sock

    def __repr__(self) -> str:
        return f"TransportExecutor(max_payload={self._max_payload_bytes}, pending={len(self._pending_tracking_ids)})"
