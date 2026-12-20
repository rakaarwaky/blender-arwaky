"""Unit tests for CliActionRouter and McpContainer render orchestrator wiring."""

from __future__ import annotations

from dataclasses import dataclass

from modules.cli.src.surface_cli_action_router import CliActionRouter
from modules.mcp.src.root_mcp_container import McpContainer
from modules.render.src.contract_render_aggregate import IRenderAggregate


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


def test_mcp_container_wires_render_orchestrator() -> None:
    container = McpContainer()
    container.wire()
    assert isinstance(container.render, IRenderAggregate)  # nosec B101
