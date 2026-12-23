"""Gateway capability: ICodeExecutionProtocol adapter over Blender socket transport."""

from __future__ import annotations

from collections.abc import Callable

from .contract_gateway_protocol import ICodeExecutionProtocol
from .taxonomy_gateway_vo import CodeExecutionOutcomeVO, CodeExecutionVO
from .utility_socket_transport import send_socket_command


# ─── Block 1: Module Declaration ─────────────────────────────────────────────
class SocketCodeExecutor(ICodeExecutionProtocol):
    """Thin ICodeExecutionProtocol adapter over the Blender addon TCP socket."""

    def __init__(self, port_provider: Callable[[], int] | None = None) -> None:
        self._port_provider = port_provider

    # ─── Block 2: Module Contract ───────────────────────────────────────────
    def execute_blender_code(self, request: CodeExecutionVO) -> CodeExecutionOutcomeVO:
        """Send generated Blender Python code to the active addon TCP server."""
        raw_code = getattr(request, "code", request)
        port = _resolve_port(self._port_provider)
        response = send_socket_command("execute_blender_code", {"code": str(raw_code)}, port=port)
        if response.get("status") != "success":
            raise RuntimeError(str(response.get("message", "Blender code execution failed")))
        result = response.get("result", {})
        output = result.get("output", "") if isinstance(result, dict) else str(result)
        return CodeExecutionOutcomeVO(
            status="success",
            output=str(output) if not isinstance(result, dict) or "output" in result else str(result),
        )


# ─── Block 3: Module Helpers ─────────────────────────────────────────────────
def _resolve_port(port_provider: Callable[[], int] | None) -> int:
    return port_provider() if port_provider is not None else 9876
