"""Capability: Transport connection establishment.

Idempotent connection setup and teardown. Implements IConnectionProtocol.

Delegates transport messaging to ITransportProtocol.
"""

from __future__ import annotations

import hashlib
import json
import logging
import time
import uuid
from contextlib import suppress
from socket import SocketType, create_connection

from modules.shared.src.gateway.contract_connection_protocol import (
    IConnectionProtocol,
)
from modules.shared.src.gateway.contract_transport_protocol import (
    ITransportProtocol,
)
from modules.shared.src.gateway.taxonomy_gateway_constant import (
    DEFAULT_PROTOCOL_VERSION,
)
from modules.shared.src.gateway.taxonomy_gateway_error import (
    AuthenticationError,
    BlenderConnectionFailureError,
    ConnectionConfigError,
    TransportParseError,
    VersionMismatchError,
)
from modules.shared.src.gateway.taxonomy_gateway_vo import (
    ConnectionConfigVO,
    ConnectionOutcomeVO,
    ConnectionState,
    TransportMessageVO,
)

logger = logging.getLogger("BlenderMCPServer")


class ConnectionExecutor(IConnectionProtocol):
    """Concrete implementation for transport connection establishment."""

    # ─── Block 1: Module Declaration ───
    def __init__(
        self,
        transport: ITransportProtocol,
        config: ConnectionConfigVO | None = None,
    ) -> None:
        validated_config = config or ConnectionConfigVO()
        if not validated_config.host or not validated_config.port:
            raise ConnectionConfigError(
                message="ConnectionConfigVO requires host and port",
                details={"host": validated_config.host, "port": validated_config.port},
            )
        self._socket: SocketType | None = None
        self._transport: ITransportProtocol = transport
        self._config: ConnectionConfigVO = validated_config
        self._state: ConnectionState = ConnectionState.DISCONNECTED
        self._protocol_version: str = ""
        self._endpoint_summary: str = ""
        self._capabilities: tuple[str, ...] = ()

    # ─── Block 2: Module Contract ───
    def establish_connection(self) -> ConnectionOutcomeVO:
        if self._state == ConnectionState.CONNECTED:
            logger.info("Already connected — idempotent")
            return ConnectionOutcomeVO(
                state=ConnectionState.CONNECTED,
                protocol_version=self._protocol_version,
                transport_type=self._config.transport_type,
                endpoint_summary=f"{self._config.host}:{self._config.port}",
                capabilities=self._capabilities,
            )

        start_time = time.time()
        self._state = ConnectionState.CONNECTING
        logger.info("Establishing connection to %s:%d", self._config.host, self._config.port)

        sock: SocketType | None = None
        try:
            timeout = self._config.timeout_seconds or 30.0
            sock = create_connection((self._config.host, self._config.port), timeout=timeout)
            self._endpoint_summary = f"{self._config.host}:{self._config.port}"
            self._transport.set_socket(sock)
            handshake_response = self._perform_handshake()
            self._protocol_version = handshake_response.get("protocol_version", self._config.protocol_version)
            if not self._is_protocol_compatible():
                raise VersionMismatchError(
                    expected=self._config.protocol_version or DEFAULT_PROTOCOL_VERSION,
                    actual=self._protocol_version,
                )
            self._authenticate_if_needed()
            self._socket = sock
            self._state = ConnectionState.CONNECTED
            duration_ms = (time.time() - start_time) * 1000
            logger.info(
                "Connection established (v%s, %.1fms)",
                self._protocol_version,
                duration_ms,
            )
            return ConnectionOutcomeVO(
                state=ConnectionState.CONNECTED,
                protocol_version=self._protocol_version,
                transport_type=self._config.transport_type,
                endpoint_summary=self._endpoint_summary,
                capabilities=self._capabilities,
            )
        except VersionMismatchError:
            self._safe_close_socket(sock)
            raise
        except AuthenticationError:
            self._safe_close_socket(sock)
            raise
        except Exception as e:
            self._safe_close_socket(sock)
            self._state = ConnectionState.FAILED
            logger.error("Connection failed: %s", e)
            raise BlenderConnectionFailureError(
                message=f"Connection to {self._config.host}:{self._config.port} failed: {e}",
                _details={"host": self._config.host, "port": self._config.port},
            ) from e

    def disconnect(self) -> None:
        if self._state == ConnectionState.CLOSED or self._state == ConnectionState.DISCONNECTED:
            logger.debug("Already disconnected — idempotent")
            return
        try:
            if self._socket:
                self.close()
        except Exception as e:
            logger.warning("Error during disconnect: %s", e)
        finally:
            self._state = ConnectionState.CLOSED
            self._socket = None
            logger.info("Connection closed")

    def get_state(self) -> ConnectionState:
        return self._state

    # ─── Block 3: Module Helpers ───
    def _safe_close_socket(self, sock: SocketType | None) -> None:
        with suppress(Exception):
            if sock is not None:
                sock.close()

    def _perform_handshake(self) -> dict:
        handshake_request = TransportMessageVO(
            tracking_id=str(uuid.uuid4()),
            operation_class="handshake",
            payload=json.dumps(
                {
                    "type": "handshake",
                    "protocol_version": self._config.protocol_version,
                }
            ).encode("utf-8"),
        )
        outcome = self._transport.send_request(handshake_request)
        if not outcome.payload:
            raise TransportParseError("Empty handshake response payload")
        response = json.loads(outcome.payload.decode("utf-8"))
        self._protocol_version = response.get("protocol_version", self._config.protocol_version)
        self._capabilities = tuple(response.get("capabilities", []))
        return response

    def _is_protocol_compatible(self) -> bool:
        return self._protocol_version.startswith("1.") or self._protocol_version.startswith("2.")

    def _authenticate_if_needed(self) -> None:
        if not self._config.auth_enabled or not self._config.auth_material:
            return
        credential_hash = hashlib.sha256(self._config.auth_material.encode("utf-8")).hexdigest()
        auth_request = TransportMessageVO(
            tracking_id=str(uuid.uuid4()),
            operation_class="authentication",
            payload=json.dumps(
                {
                    "type": "auth",
                    "credential_hash": credential_hash,
                }
            ).encode("utf-8"),
        )
        try:
            outcome = self._transport.send_request(auth_request)
            if outcome.status != "success":
                raise AuthenticationError(f"Authentication failed: {outcome.error or 'unknown error'}")
        except AuthenticationError:
            raise
        except Exception as exc:
            raise AuthenticationError(f"Authentication transport error: {exc}") from None

    def __repr__(self) -> str:
        return f"ConnectionExecutor(state={self._state.value})"
