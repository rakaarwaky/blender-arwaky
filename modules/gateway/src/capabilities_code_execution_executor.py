"""Capability: Sync raw Python code execution (FR-GWY-005).

Validates code via the injected security policy before transport. Enforces
timeout. Truncates oversized output. Does not manage background task
lifecycle. Delegates security validation to gateway-local
ICodeValidationProtocol (wired to security validator). Delegates code
transport to the gateway transport feature (ITransportProtocol).
"""

from __future__ import annotations

import logging
import time
import uuid

from modules.shared.src.gateway.contract_code_execution_protocol import ICodeExecutionProtocol
from modules.shared.src.gateway.contract_code_validation_protocol import ICodeValidationProtocol
from modules.shared.src.gateway.contract_transport_protocol import ITransportProtocol
from modules.shared.src.gateway.taxonomy_gateway_error import (
    SecurityViolationError,
    TimeoutError,
)
from modules.shared.src.gateway.taxonomy_gateway_vo import (
    CodeExecutionOutcomeVO,
    CodeExecutionVO,
    TransportMessageVO,
    TransportOutcomeVO,
)
from modules.shared.src.security.taxonomy_security_vo import (
    CodeValidationVO,
)

logger = logging.getLogger("BlenderMCPServer")


# ─── Block 1: Module Declaration ───
class CodeExecutionExecutor(ICodeExecutionProtocol):
    """Concrete implementation for raw Python code execution.

    FR-GWY-005: Validates via security policy before transport. Enforces timeout.
    Truncates oversized output. Does not manage background task lifecycle.
    Delegates security validation to ICodeValidationProtocol (gateway-local).
    Delegates code transport to ITransportProtocol.
    """

    def __init__(
        self,
        security_policy: ICodeValidationProtocol | None = None,
        transport: ITransportProtocol | None = None,
        max_output_bytes: int = 1_048_576,
        execution_timeout_seconds: float = 30.0,
    ) -> None:
        self._security_policy: ICodeValidationProtocol | None = security_policy
        self._transport: ITransportProtocol | None = transport
        self._max_output_bytes: int = max_output_bytes
        self._execution_timeout_seconds: float = execution_timeout_seconds

# ─── Block 2: Module Contract ───
    def execute_blender_code(self, request: CodeExecutionVO) -> CodeExecutionOutcomeVO:
        if self._security_policy is None:
            return CodeExecutionOutcomeVO(
                status="error",
                error_message="Security policy not configured",
            )
        if self._transport is None:
            return CodeExecutionOutcomeVO(
                status="error",
                error_message="Transport not configured",
            )
        start_time = time.time()
        try:
            self._validate_code(request)
        except SecurityViolationError:
            logger.error("Code execution blocked by security policy")
            raise
        timeout = request.timeout_override_seconds or self._execution_timeout_seconds
        try:
            outcome = self._execute_via_transport(request, timeout)
            duration_ms = (time.time() - start_time) * 1000
            output = outcome.payload.decode("utf-8") if outcome.payload else ""
            truncated = False
            if len(output.encode("utf-8")) > self._max_output_bytes:
                output = output[: self._max_output_bytes]
                truncated = True
            logger.debug(
                "Code execution complete: status=%s, %.1fms, truncated=%s",
                outcome.status,
                duration_ms,
                truncated,
            )
            return CodeExecutionOutcomeVO(
                status=outcome.status,
                output=output,
                truncated=truncated,
                duration_ms=duration_ms,
                error_category=outcome.error,
                error_message=outcome.error,
            )
        except TimeoutError:
            logger.error("Code execution timed out after %.1fs", timeout)
            return CodeExecutionOutcomeVO(
                status="timeout",
                error_message=f"Execution timed out after {timeout}s",
                duration_ms=(time.time() - start_time) * 1000,
            )
        except Exception as e:
            logger.error("Code execution failed: %s", e)
            return CodeExecutionOutcomeVO(
                status="error",
                error_category="runtime",
                error_message=str(e),
                duration_ms=(time.time() - start_time) * 1000,
            )

# ─── Block 3: Module Helpers ───
    def _validate_code(self, request: CodeExecutionVO) -> None:
        security_request = CodeValidationVO(
            code_text=request.code,
            max_code_size=100_000,
            strict_mode=True,
            execution_context="gateway_code_execution",
        )
        result = self._security_policy.validate_code(security_request)
        if not result.allowed:
            violation_descriptions = "; ".join(v.description for v in result.violations)
            raise SecurityViolationError(f"Code validation failed: {violation_descriptions}")

    def _execute_via_transport(self, request: CodeExecutionVO, timeout_seconds: float) -> TransportOutcomeVO:
        tracking_id = request.tracking_id or str(uuid.uuid4())
        transport_request = TransportMessageVO(
            tracking_id=tracking_id,
            operation_class="code_execution",
            payload=request.code.encode("utf-8"),
            timeout_override_seconds=timeout_seconds,
        )
        return self._transport.send_request(transport_request)

    def __repr__(self) -> str:
        return (
            f"CodeExecutionExecutor(security={self._security_policy!r}, "
            f"transport={self._transport!r}, "
            f"max_output={self._max_output_bytes}, "
            f"timeout={self._execution_timeout_seconds})"
        )
