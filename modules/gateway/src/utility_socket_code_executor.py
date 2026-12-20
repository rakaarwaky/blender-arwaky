"""Gateway utility: shared socket-backed Blender code executor factory.

Used by MCP and CLI composition roots to run Blender Python snippets over
an injected BlenderSocketClient factory without duplicating transport code.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from types import SimpleNamespace
from typing import Any


def create_socket_code_executor(
    port_provider: Callable[[], int],
    socket_client_factory: Callable[[int], Any],
) -> Any:
    """Create a lazy socket-backed code executor delegating to an injected socket client."""

    async def execute_blender_code(
        code: str,
        _request_id: str | None = None,
    ) -> dict[str, Any]:
        port = port_provider()
        with socket_client_factory(port) as client:
            response = client.send_command("execute_blender_code", {"code": code})
        if response.get("status") != "success":
            raise RuntimeError(str(response.get("message", "Blender execution failed")))
        result = response.get("result", {})
        return result if isinstance(result, dict) else {"result": result}

    async def execute_python(code: str) -> str:
        res = await execute_blender_code(code)
        return json.dumps(res)

    return SimpleNamespace(
        execute_blender_code=execute_blender_code,
        execute_python=execute_python,
    )
