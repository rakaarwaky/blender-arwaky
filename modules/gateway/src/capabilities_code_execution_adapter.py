"""Capability: Async code execution adapter (FR-GWY-005).

Delegates raw Python code execution to the injected Blender connection port
and publishes a CodeExecuted event on success. Enforces timeout and truncates
oversized output with a truncation indicator. Does not manage background
task lifecycle.
"""

from __future__ import annotations

import asyncio
import logging
import time

from modules.shared.src.gateway.contract_code_execution_protocol import ICodeExecutionProtocol
from modules.shared.src.gateway.contract_connection_protocol import IBlenderConnectionProtocol
from modules.shared.src.gateway.contract_event_protocol import IEventPublisher
from modules.shared.src.gateway.taxonomy_gateway_constant import (
    DEFAULT_EXECUTION_TIMEOUT_MS,
    MAX_EXECUTION_OUTPUT_BYTES,
)
from modules.shared.src.gateway.taxonomy_gateway_error import (
    ConnectionClosedError,
    ExecutionTimeoutError,
)
from modules.shared.src.gateway.taxonomy_gateway_event import (
    CodeExecuted,
)
from modules.shared.src.gateway.taxonomy_gateway_vo import (
    ExecutionResult,
    ExecutionStatus,
)

logger = logging.getLogger("BlenderMCPServer")


# ─── Block 1: Module Declaration ───
class CodeExecutionAdapter(ICodeExecutionProtocol):
    """Async code execution adapter delegating to connection and events."""

    def __init__(
        self,
        connection_port: IBlenderConnectionProtocol,
        event_publisher: IEventPublisher,
        default_timeout_ms: float = DEFAULT_EXECUTION_TIMEOUT_MS,
        max_output_bytes: int = MAX_EXECUTION_OUTPUT_BYTES,
    ) -> None:
        self._connection = connection_port
        self._event_publisher = event_publisher
        self._default_timeout_ms = default_timeout_ms
        self._max_output_bytes = max_output_bytes

# ─── Block 2: Module Contract ───
    async def execute_blender_code(
        self,
        code: str,
        request_id: str | None = None,
    ) -> ExecutionResult:
        start = time.monotonic()
        try:
            result = await asyncio.wait_for(
                self._connection.send_command(
                    action="execute_blender_code",
                    params={"code": code},
                    request_id=request_id,
                    timeout_ms=self._default_timeout_ms,
                ),
                timeout=self._default_timeout_ms / 1000.0,
            )
            elapsed_ms = (time.monotonic() - start) * 1000
            data = result.data if result.data is not None else ""
            truncated = False
            if isinstance(data, str):
                encoded = data.encode("utf-8")
                if len(encoded) > self._max_output_bytes:
                    data = encoded[: self._max_output_bytes].decode("utf-8", errors="ignore") + "\n...[truncated]"
                    truncated = True
            exec_result = ExecutionResult(
                status=ExecutionStatus("success"),
                data=data,
                truncated=truncated,
                execution_time_ms=elapsed_ms,
                request_id=request_id,
            )
            await self._event_publisher.publish(
                CodeExecuted(
                    request_id=request_id or "",
                    execution_time_ms=elapsed_ms,
                    truncated=truncated,
                )
            )
            return exec_result
        except asyncio.TimeoutError:
            elapsed_ms = (time.monotonic() - start) * 1000
            raise ExecutionTimeoutError(
                timeout_ms=self._default_timeout_ms,
                details={"request_id": request_id},
            ) from None
        except ConnectionClosedError:
            raise
        except Exception as e:
            elapsed_ms = (time.monotonic() - start) * 1000
            raise RuntimeError(f"Code execution failed: {e}") from e

# ─── Block 3: Module Helpers ───
    def __repr__(self) -> str:
        return f"CodeExecutionAdapter(timeout={self._default_timeout_ms}ms)"
