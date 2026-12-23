"""Unit tests for the shared socket-backed Blender code executor factory."""

from __future__ import annotations

import json
from contextlib import contextmanager

import pytest

from modules.gateway.src.utility_socket_code_executor import create_socket_code_executor


class _FakeSocketClient:
    """Stub socket client implementing the context-manager contract the factory expects."""

    def __init__(self, response: dict):
        self._response = response
        self.sent: list[tuple[str, dict]] = []

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def send_command(self, command: str, payload: dict) -> dict:
        self.sent.append((command, payload))
        return self._response


def _make_executor(response: dict):
    @contextmanager
    def fake_factory(_port: int):
        yield _FakeSocketClient(response)

    return create_socket_code_executor(port_provider=lambda: 8765, socket_client_factory=fake_factory)


async def test_success_dict_result_passthrough():
    executor = _make_executor({"status": "success", "result": {"changed": True, "object_name": "Cube"}})
    result = await executor.execute_blender_code("pass")
    assert result == {"changed": True, "object_name": "Cube"}


async def test_success_non_dict_result_passthrough():
    executor = _make_executor({"status": "success", "result": "42"})
    result = await executor.execute_blender_code("pass")
    assert result == "42"


async def test_failure_status_raises_runtime_error():
    executor = _make_executor({"status": "error", "message": "bridge down"})
    with pytest.raises(RuntimeError, match="bridge down"):
        await executor.execute_blender_code("pass")


async def test_execute_python_wraps_result_as_json():
    executor = _make_executor({"status": "success", "result": "42"})
    result = await executor.execute_python("pass")
    assert json.loads(result) == "42"


async def test_addon_error_envelope_translated_to_value_error():
    """The real socket pipeline returns the addon envelope, not a raw dict.

    The Blender addon's execute_blender_code never raises — it returns
    {"executed": False, "error": ...} on Blender-side failure. The
    sculpting layer's execute_gateway_code translates that envelope into
    ValueError (mesh markers) or RuntimeError (other failures).
    """
    from modules.sculpting.src.utility_sculpting_executor_support import (
        execute_gateway_code,
    )

    # Non-mesh failure envelope → ValueError with the original marker text
    envelope = {"executed": False, "error": "Object is not a mesh: Cam"}
    executor = _make_executor({"status": "success", "result": envelope})
    with pytest.raises(ValueError, match="Object is not a mesh: Cam"):
        await execute_gateway_code(executor, "code", operation="set_sculpt_mode")

    # Missing object failure envelope → ValueError
    envelope2 = {"executed": False, "error": "Object not found: Missing"}
    executor2 = _make_executor({"status": "success", "result": envelope2})
    with pytest.raises(ValueError, match="Object not found: Missing"):
        await execute_gateway_code(executor2, "code", operation="set_sculpt_mode")

    # Generic Blender-side failure envelope → RuntimeError
    envelope3 = {"executed": False, "error": "bpy.ops.sculpt.mask_init: unknown mode"}
    executor3 = _make_executor({"status": "success", "result": envelope3})
    with pytest.raises(RuntimeError, match="gateway failure"):
        await execute_gateway_code(executor3, "code", operation="init_mask")

    # Success envelope with printed JSON string → unwrapped payload
    success = {"executed": True, "result": '{"changed": true, "operation": "init_mask"}'}
    executor4 = _make_executor({"status": "success", "result": success})
    parsed = await execute_gateway_code(executor4, "code", operation="init_mask")
    assert parsed == '{"changed": true, "operation": "init_mask"}'
