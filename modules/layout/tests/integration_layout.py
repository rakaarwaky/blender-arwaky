"""Integration tests for modules/layout: DI container and CLI/MCP wiring."""

from __future__ import annotations

from modules.cli.src.surface_cli_action_router import CliActionRouter
from modules.layout.src import ILayoutAggregate, create_layout_container
from modules.mcp.src.root_mcp_container import create_mcp_feature


class _DummyExecutor:
    async def execute_blender_code(self, _request: object) -> dict[str, object]:
        return {"output": '{"scene_name": "Main", "changed": true, "target_name": "Cube"}'}


def test_layout_di_wiring_integration() -> None:
    container = create_layout_container(code_executor=_DummyExecutor())
    agg = container.aggregate
    assert isinstance(agg, ILayoutAggregate)

    router = CliActionRouter(object(), layout=agg)
    res = router.execute_action("get_scene_info", {"limit": 5})
    assert res["scene_name"] == "Main"

    mcp = create_mcp_feature()
    assert isinstance(mcp.layout, ILayoutAggregate)
