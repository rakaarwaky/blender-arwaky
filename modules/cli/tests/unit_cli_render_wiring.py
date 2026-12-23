"""Unit tests for CliActionRouter and McpContainer render orchestrator wiring."""

from __future__ import annotations

from dataclasses import dataclass

import pytest

from modules.cli.src.surface_cli_action_router import CliActionRouter
from modules.gateway.src.capabilities_socket_client import SocketCodeExecutor
from modules.mcp.src.root_mcp_container import McpContainer
from modules.render.src.contract_render_aggregate import IRenderAggregate
from modules.shared.src.taxonomy_core_vo import ToolName


@dataclass
class _StubRenderResult:
    success: bool = True
    applied_view_transform: str = "AgX"


class _StubRenderOrchestrator:
    def __init__(self) -> None:
        self.calls: list[tuple[str, object]] = []

    async def configure_color_management(self, request: object) -> _StubRenderResult:
        self.calls.append(("configure_color_management", request))
        return _StubRenderResult()

    async def configure_freestyle(self, request: object) -> _StubRenderResult:
        self.calls.append(("configure_freestyle", request))
        return _StubRenderResult()


def test_cli_action_router_routes_render_actions_to_render_orchestrator() -> None:
    stub_render = _StubRenderOrchestrator()
    router = CliActionRouter(launcher=object(), render=stub_render)

    result = router.execute_action(
        "configure_color_management",
        {"view_transform": "AgX", "display_device": "sRGB"},
    )
    assert result["success"] is True  # nosec B101
    assert result["applied_view_transform"] == "AgX"  # nosec B101
    assert len(stub_render.calls) == 1  # nosec B101


def test_cli_action_router_coerces_lists_and_rejects_unknown_params() -> None:
    stub_render = _StubRenderOrchestrator()
    router = CliActionRouter(launcher=object(), render=stub_render)

    ok = router.execute_action(
        "configure_freestyle",
        {"modules": ["LINES", "CREASE"], "color": [1.0, 0.0, 0.0, 1.0]},
    )
    assert ok["success"] is True  # nosec B101
    req = stub_render.calls[-1][1]
    assert req.modules == ("LINES", "CREASE")  # type: ignore[attr-defined]  # nosec B101
    assert req.color == (1.0, 0.0, 0.0, 1.0)  # type: ignore[attr-defined]  # nosec B101

    bad = router.execute_action("configure_freestyle", {"bogus_key": 123})
    assert bad["success"] is False  # nosec B101
    assert bad["category"] == "validation_error"  # nosec B101


@pytest.mark.asyncio
async def test_mcp_container_wires_render_orchestrator_and_routes_render_commands() -> None:
    container = McpContainer()
    container.wire()
    assert isinstance(container.render, IRenderAggregate)  # nosec B101
    stub_render = _StubRenderOrchestrator()
    container._routing._render = stub_render  # type: ignore[attr-defined]
    res = await container.routing.route_tool_call(
        ToolName("execute_command"),
        {"action": "configure_freestyle", "args": {"modules": ["LINES"]}},
    )
    assert res["success"] is True  # nosec B101
    assert len(stub_render.calls) == 1  # nosec B101


@pytest.mark.asyncio
async def test_socket_code_executor_raises_on_error_response(monkeypatch: pytest.MonkeyPatch) -> None:
    class _FakeClient:
        def __init__(self, port: int = 9876) -> None:
            self.port = port

        def __enter__(self) -> _FakeClient:
            return self

        def __exit__(self, *_args: object) -> None:
            return None

        def send_command(self, _cmd: str, _params: dict[str, object]) -> dict[str, object]:
            return {"status": "error", "message": "SyntaxError in Blender script"}

    monkeypatch.setattr("modules.gateway.src.capabilities_socket_client.BlenderSocketClient", _FakeClient)
    executor = SocketCodeExecutor()
    with pytest.raises(RuntimeError, match="SyntaxError in Blender script"):
        await executor.execute_python("1/0")
