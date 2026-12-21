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
    """Create a lazy socket-backed code executor delegating to an injected socket client.

    The Blender addon's ``execute_blender_code`` command always returns the
    JSON string printed by the executed snippet (or ``""`` when nothing was
    printed), never the raw command envelope. The ``status`` field is the
    transport-level signal: non-success responses raise.
    """

    async def execute_blender_code(
        code: str,
        _request_id: str | None = None,
    ) -> object:
        port = port_provider()
        with socket_client_factory(port) as client:
            response = client.send_command("execute_blender_code", {"code": code})
        if response.get("status") != "success":
            raise RuntimeError(str(response.get("message", "Blender execution failed")))
        # The addon returns the JSON string printed by the generated code;
        # downstream parsers (e.g. sculpting) decode it as a mutation payload.
        return response.get("result", "")

    async def execute_python(code: str) -> str:
        res = await execute_blender_code(code)
        return json.dumps(res)

    return SimpleNamespace(
        execute_blender_code=execute_blender_code,
        execute_python=execute_python,
    )
