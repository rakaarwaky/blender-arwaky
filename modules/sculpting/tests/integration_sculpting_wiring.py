"""Integration tests for sculpting wiring across Dispatcher, CLI, and MCP."""

from __future__ import annotations

from dataclasses import dataclass, field

import pytest

from modules.cli.src.surface_cli_action_router import CliActionRouter
from modules.dispatcher.src.taxonomy_dispatcher_constant import DISPATCHER_ACTION_SCHEMAS
from modules.mcp.src.root_mcp_container import McpContainer
from modules.root_cli_main_entry import _build_parser
from modules.sculpting.src.root_sculpting_container import create_sculpting_feature

EXPECTED_SCULPTING_ACTIONS = {
    "set_sculpt_mode",
    "symmetrize_sculpt",
    "set_pivot_position",
    "apply_brush_stroke",
    "apply_mesh_filter",
    "apply_cloth_filter",
    "configure_dyntopo",
    "flood_fill_dyntopo",
    "configure_multires",
    "subdivide_multires",
    "voxel_remesh",
    "quad_remesh",
    "init_mask",
    "filter_mask",
    "mask_from_cavity",
    "extract_masked_mesh",
    "init_face_sets",
    "create_face_set",
    "edit_face_set",
    "extract_face_set",
}


@dataclass
class _StubExecutor:
    calls: list[str] = field(default_factory=list)

    async def execute_blender_code(self, code: str) -> dict[str, object]:
        self.calls.append(code)
        return {"changed": True, "object_name": "SculptCube"}


def test_dispatcher_catalog_registers_all_sculpting_actions() -> None:
    assert "sculpting" in DISPATCHER_ACTION_SCHEMAS
    assert set(DISPATCHER_ACTION_SCHEMAS["sculpting"].keys()) == EXPECTED_SCULPTING_ACTIONS


def test_cli_action_router_routes_sculpting_actions() -> None:
    executor = _StubExecutor()
    sculpting = create_sculpting_feature(executor)
    router = CliActionRouter(launcher=object(), sculpting=sculpting)

    res = router.execute_action(
        "set_sculpt_mode",
        {"object_name": "SculptCube", "enabled": True, "symmetry_x": True},
    )
    assert res["changed"] is True
    assert res["object_name"] == "SculptCube"
    assert len(executor.calls) == 1

    res2 = router.execute_action(
        "voxel_remesh",
        {"object_name": "SculptCube", "voxel_size": 0.05},
    )
    assert res2["changed"] is True
    assert len(executor.calls) == 2


def test_cli_parser_exposes_sculpting_subcommands() -> None:
    parser = _build_parser()
    args = parser.parse_args(["sculpting", "set-sculpt-mode", "--object-name", "SculptCube"])
    assert args.action_name == "set_sculpt_mode"
    assert args.object_name == "SculptCube"


@pytest.mark.asyncio
async def test_mcp_container_wires_sculpting_and_schemas() -> None:
    executor = _StubExecutor()
    container = McpContainer()
    container.wire(code_executor=executor)

    assert container.sculpting is not None
    schemas = await container.schema.get_tool_schemas()
    names = {item["name"] for item in schemas}
    assert EXPECTED_SCULPTING_ACTIONS.issubset(names)
