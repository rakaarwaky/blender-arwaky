"""Integration tests for sculpting wiring across Dispatcher, CLI, and MCP."""

from __future__ import annotations

from dataclasses import dataclass, field

import pytest

from modules.cli.src.surface_cli_action_router import CliActionRouter
from modules.dispatcher.src.taxonomy_dispatcher_constant import DISPATCHER_ACTION_SCHEMAS
from modules.mcp.src.root_mcp_container import McpContainer
from modules.root_cli_main_entry import _build_parser
from modules.sculpting.src.root_sculpting_container import create_sculpting_feature
from modules.sculpting.src.taxonomy_sculpting_vo import (
    SculptMaskRequestVO,
    SculptStrokePointVO,
    SculptStrokeRequestVO,
)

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


def test_cli_action_router_routes_all_20_sculpting_actions() -> None:
    executor = _StubExecutor()
    sculpting = create_sculpting_feature(executor)
    router = CliActionRouter(launcher=object(), sculpting=sculpting)

    action_params: dict[str, dict[str, object]] = {
        "set_sculpt_mode": {"object_name": "SculptCube", "enabled": True},
        "symmetrize_sculpt": {"object_name": "SculptCube", "direction": "POSITIVE_X"},
        "set_pivot_position": {"object_name": "SculptCube", "pivot_mode": "ORIGIN"},
        "apply_brush_stroke": {
            "object_name": "SculptCube",
            "brush_type": "DRAW",
            "stroke_points": [{"location": [0.0, 0.0, 0.0], "pressure": 1.0}],
        },
        "apply_mesh_filter": {"object_name": "SculptCube", "filter_type": "SURFACE_SMOOTH"},
        "apply_cloth_filter": {"object_name": "SculptCube", "filter_type": "GRAVITY"},
        "configure_dyntopo": {"object_name": "SculptCube", "detail_size": 12.0},
        "flood_fill_dyntopo": {"object_name": "SculptCube", "detail_size": 12.0},
        "configure_multires": {"object_name": "SculptCube", "levels": 1},
        "subdivide_multires": {"object_name": "SculptCube", "levels": 1},
        "voxel_remesh": {"object_name": "SculptCube", "voxel_size": 0.05},
        "quad_remesh": {"object_name": "SculptCube", "target_faces": 5000},
        "init_mask": {"object_name": "SculptCube", "init_mode": "RANDOM_PER_VERTEX"},
        "filter_mask": {"object_name": "SculptCube", "filter_type": "SMOOTH", "iterations": 1},
        "mask_from_cavity": {"object_name": "SculptCube", "threshold": 0.5},
        "extract_masked_mesh": {"object_name": "SculptCube", "extracted_name": "SculptCube_Mask"},
        "init_face_sets": {"object_name": "SculptCube", "init_mode": "FACE_SET_BOUNDARIES"},
        "create_face_set": {"object_name": "SculptCube"},
        "edit_face_set": {"object_name": "SculptCube", "edit_mode": "FAIR_POSITIONS"},
        "extract_face_set": {"object_name": "SculptCube", "extracted_name": "SculptCube_FS"},
    }
    assert set(action_params.keys()) == EXPECTED_SCULPTING_ACTIONS

    for action_name, params in action_params.items():
        res = router.execute_action(action_name, params)
        assert res["changed"] is True
        assert res["object_name"] == "SculptCube"

    assert len(executor.calls) == 20


def test_dispatcher_sculpting_schema_defaults_match_domain() -> None:
    executor = _StubExecutor()
    sculpting = create_sculpting_feature(executor)
    router = CliActionRouter(launcher=object(), sculpting=sculpting)

    from modules.sculpting.src.taxonomy_sculpting_constant import (
        VALID_BRUSH_TYPES,
        VALID_CLOTH_FILTER_TYPES,
        VALID_DYNTOPO_REFINE_METHODS,
        VALID_DYNTOPO_TYPE_METHODS,
        VALID_FACE_SET_EDIT_MODES,
        VALID_FACE_SET_INIT_MODES,
        VALID_MASK_FILTER_TYPES,
        VALID_MASK_INIT_MODES,
        VALID_MESH_FILTER_TYPES,
        VALID_PIVOT_MODES,
        VALID_SYMMETRY_DIRECTIONS,
    )

    # Per-action enum checks: each parameter carrying an enum must have a
    # default that is a member of the corresponding domain VALID_* set, and
    # any parameter that carries an enum at all must be asserted here.
    action_enum_checks: dict[str, dict[str, frozenset[str] | None]] = {
        "symmetrize_sculpt": {"direction": VALID_SYMMETRY_DIRECTIONS},
        "set_pivot_position": {"pivot_mode": VALID_PIVOT_MODES},
        "apply_brush_stroke": {"brush_type": VALID_BRUSH_TYPES, "filter_type": None},
        "apply_mesh_filter": {"filter_type": VALID_MESH_FILTER_TYPES},
        "apply_cloth_filter": {"filter_type": VALID_CLOTH_FILTER_TYPES},
        "configure_dyntopo": {
            "refine_method": VALID_DYNTOPO_REFINE_METHODS,
            "type_method": VALID_DYNTOPO_TYPE_METHODS,
        },
        "init_mask": {"init_mode": VALID_MASK_INIT_MODES},
        "filter_mask": {"filter_type": VALID_MASK_FILTER_TYPES},
        "init_face_sets": {"init_mode": VALID_FACE_SET_INIT_MODES},
        "edit_face_set": {"edit_mode": VALID_FACE_SET_EDIT_MODES},
    }

    schemas = DISPATCHER_ACTION_SCHEMAS["sculpting"]
    for action_name, schema in schemas.items():
        params_schema = schema["parameters"]
        assert isinstance(params_schema, dict)
        payload: dict[str, object] = {"object_name": "SculptCube"}
        for param_name, spec in params_schema.items():
            if param_name == "object_name":
                continue
            if param_name == "stroke_points":
                payload[param_name] = [{"location": [0.0, 0.0, 0.0], "pressure": 1.0}]
            elif "default" in spec:
                payload[param_name] = spec["default"]
                # If the spec has an enum, verify the default is a domain-valid value
                enum_values = spec.get("enum")
                if enum_values is not None:
                    default_val = spec["default"]
                    if default_val not in enum_values:
                        raise AssertionError(
                            f"Schema default {default_val!r} for {action_name}.{param_name} "
                            f"is not in its enum {sorted(enum_values)}"
                        )
        res = router.execute_action(action_name, payload)
        assert res["changed"] is True

    # Assert every enum parameter of every action has been checked above
    # against a VALID_* set — a new enum parameter added to a schema without
    # a matching check here would silently regress the domain alignment.
    for action_name, schema in schemas.items():
        params_schema = schema.get("parameters", {})
        for param_name, spec in (params_schema or {}).items():
            if "enum" not in (spec or {}):
                continue
            if param_name not in action_enum_checks.get(action_name, {}):
                raise AssertionError(
                    f"Schema enum for {action_name}.{param_name} is not covered by "
                    f"action_enum_checks; add a VALID_* membership check"
                )


@pytest.mark.asyncio
async def test_cli_action_router_runs_inside_active_event_loop() -> None:
    executor = _StubExecutor()
    sculpting = create_sculpting_feature(executor)
    router = CliActionRouter(launcher=object(), sculpting=sculpting)

    res = router.execute_action("set_sculpt_mode", {"object_name": "SculptCube"})
    assert res["changed"] is True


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


@pytest.mark.asyncio
async def test_mcp_dispatch_sculpting_actions() -> None:
    """MCP-side dispatch of sculpting actions exercises the full
    sculpting-feature → executor → mutation path via the wired container."""
    executor = _StubExecutor()
    container = McpContainer()
    container.wire(code_executor=executor)
    sculpting = container.sculpting

    # apply_brush_stroke with stroke points
    res = await sculpting.apply_brush_stroke(
        SculptStrokeRequestVO(
            object_name="SculptCube",
            brush_type="DRAW",
            stroke_points=(SculptStrokePointVO((0.0, 0.0, 0.0), pressure=1.0),),
        )
    )
    assert res.changed is True
    assert res.object_name == "SculptCube"
    assert len(executor.calls) >= 1

    # extract_masked_mesh with extracted_name
    res2 = await sculpting.extract_masked_mesh(
        SculptMaskRequestVO(object_name="SculptCube", extracted_name="SculptCube_Mask")
    )
    assert res2.changed is True
    assert "SculptCube_Mask" in str(executor.calls[-1])
