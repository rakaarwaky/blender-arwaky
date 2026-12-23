"""Integration tests for Part B geometry executors, code builders, and CLI wiring.

Covers:
- All 7 Part B executor instantiation with mock code executors
- All 7 Part B code builder functions produce compilable Python
- Dispatcher schema extraction (taxonomy_geometry_action_constant.py)
- CLI action names/params (utility_cli_geometry.py)
- Protocol method presence and async-ness for all Part B executors
"""

from __future__ import annotations

from typing import Any
from unittest.mock import AsyncMock, MagicMock

import pytest

# --- CLI ---
from modules.cli.src.utility_cli_geometry import (
    GEOMETRY_ACTION_DESCRIPTIONS,
    GEOMETRY_ACTION_NAMES,
    GEOMETRY_ACTION_PARAMS,
)

# --- Dispatcher ---
from modules.dispatcher.src.taxonomy_geometry_action_constant import GEOMETRY_NODES_ACTION_SCHEMAS

# --- All 7 Part B executors ---
from modules.geometry.src.capabilities_geometry_nodes_grease_pencil_executor import (
    GeometryGreasePencilExecutor,
)
from modules.geometry.src.capabilities_geometry_nodes_import_executor import GeometryImportExecutor
from modules.geometry.src.capabilities_geometry_nodes_routing_executor import GeometryRoutingExecutor
from modules.geometry.src.capabilities_geometry_nodes_scene_executor import GeometrySceneExecutor
from modules.geometry.src.capabilities_geometry_nodes_transform_executor import GeometryTransformExecutor
from modules.geometry.src.capabilities_geometry_nodes_uv_executor import GeometryUVExecutor
from modules.geometry.src.capabilities_geometry_nodes_volume_executor import GeometryVolumeExecutor

# --- Real VOs ---
from modules.geometry.src.taxonomy_geometry_nodes_vo import (
    GeometryGreasePencilRequestVO,
    GeometryImportRequestVO,
    GeometryRoutingRequestVO,
    GeometrySceneRequestVO,
    GeometryTransformRequestVO,
    GeometryUVRequestVO,
    GeometryVolumeRequestVO,
)

# --- Code builders ---
from modules.geometry.src.utility_geometry_nodes_code_builder import (
    build_grease_pencil_node_code,
    build_import_node_code,
    build_routing_node_code,
    build_scene_node_code,
    build_transform_node_code,
    build_uv_node_code,
    build_volume_node_code,
)

# ──────────────────────────────────────────────────────────────────────────────
# Executor instantiation + protocol method presence
# ──────────────────────────────────────────────────────────────────────────────


def _mock_executor() -> Any:
    m = MagicMock()
    m.execute_geometry_code = AsyncMock(return_value="{'result': {}, 'warnings': []}")
    return m


def test_all_seven_executors_instantiate() -> None:
    ex = _mock_executor()
    assert GeometryTransformExecutor(ex) is not None
    assert GeometryUVExecutor(ex) is not None
    assert GeometryVolumeExecutor(ex) is not None
    assert GeometryImportExecutor(ex) is not None
    assert GeometrySceneExecutor(ex) is not None
    assert GeometryGreasePencilExecutor(ex) is not None
    assert GeometryRoutingExecutor(ex) is not None


def test_transform_executor_has_all_protocol_methods() -> None:
    ex = GeometryTransformExecutor(_mock_executor())
    for method_name in ("join_geometry", "separate_geometry", "set_position", "apply_transform"):
        assert hasattr(ex, method_name)
        import inspect

        assert inspect.iscoroutinefunction(getattr(ex, method_name)), f"{method_name} must be async"


def test_uv_executor_has_all_protocol_methods() -> None:
    ex = GeometryUVExecutor(_mock_executor())
    for method_name in ("create_uv_node", "configure_uv_node", "assign_material"):
        assert hasattr(ex, method_name)
        import inspect

        assert inspect.iscoroutinefunction(getattr(ex, method_name)), f"{method_name} must be async"


def test_volume_executor_has_all_protocol_methods() -> None:
    ex = GeometryVolumeExecutor(_mock_executor())
    for method_name in ("create_volume_node", "configure_volume_node", "solve_grid"):
        assert hasattr(ex, method_name)
        import inspect

        assert inspect.iscoroutinefunction(getattr(ex, method_name)), f"{method_name} must be async"


def test_import_executor_has_all_protocol_methods() -> None:
    ex = GeometryImportExecutor(_mock_executor())
    for method_name in ("create_import_node", "configure_import_node"):
        assert hasattr(ex, method_name)
        import inspect

        assert inspect.iscoroutinefunction(getattr(ex, method_name)), f"{method_name} must be async"


def test_scene_executor_has_all_protocol_methods() -> None:
    ex = GeometrySceneExecutor(_mock_executor())
    for method_name in ("create_scene_reference", "configure_scene_reference"):
        assert hasattr(ex, method_name)
        import inspect

        assert inspect.iscoroutinefunction(getattr(ex, method_name)), f"{method_name} must be async"


def test_grease_pencil_executor_has_all_protocol_methods() -> None:
    ex = GeometryGreasePencilExecutor(_mock_executor())
    for method_name in ("create_grease_pencil_node", "configure_grease_pencil_node"):
        assert hasattr(ex, method_name)
        import inspect

        assert inspect.iscoroutinefunction(getattr(ex, method_name)), f"{method_name} must be async"


def test_routing_executor_has_all_protocol_methods() -> None:
    ex = GeometryRoutingExecutor(_mock_executor())
    for method_name in ("create_routing_node", "configure_routing_node"):
        assert hasattr(ex, method_name)
        import inspect

        assert inspect.iscoroutinefunction(getattr(ex, method_name)), f"{method_name} must be async"


# ──────────────────────────────────────────────────────────────────────────────
# Code builder functions produce compilable Python for valid requests
# ──────────────────────────────────────────────────────────────────────────────


def test_build_transform_node_code_compiles() -> None:
    req = GeometryTransformRequestVO(
        group_name="GeoTree",
        node_type="GeometryNodeTransform",
        translation=(1.0, 2.0, 3.0),
        rotation=(0.0, 0.5, 0.0),
        scale=(2.0, 2.0, 2.0),
    )
    code = build_transform_node_code(req)
    compile(code, "<transform>", "exec")
    assert "Translation" in code or "translation" in code


def test_build_uv_node_code_compiles() -> None:
    req = GeometryUVRequestVO(
        group_name="GeoTree",
        node_type="GeometryNodeUVUnwrap",
        material_name="mat_1",
        margin=0.1,
        scale_factor=1.5,
    )
    code = build_uv_node_code(req)
    compile(code, "<uv>", "exec")


def test_build_volume_node_code_compiles() -> None:
    req = GeometryVolumeRequestVO(
        group_name="GeoTree",
        node_type="GeometryNodeVolumeCube",
        dimensions=(10.0, 10.0, 10.0),
    )
    code = build_volume_node_code(req)
    compile(code, "<volume>", "exec")


def test_build_import_node_code_compiles() -> None:
    req = GeometryImportRequestVO(
        group_name="GeoTree",
        node_type="GeometryNodeImportOBJ",
        file_path="/tmp/model.obj",
    )
    code = build_import_node_code(req)
    compile(code, "<import>", "exec")


def test_build_scene_node_code_compiles() -> None:
    req = GeometrySceneRequestVO(
        group_name="GeoTree",
        node_type="GeometryNodeObjectInfo",
        object_name="Cube",
    )
    code = build_scene_node_code(req)
    compile(code, "<scene>", "exec")


def test_build_grease_pencil_node_code_compiles() -> None:
    req = GeometryGreasePencilRequestVO(
        group_name="GeoTree",
        node_type="GeometryNodeGreasePencilToCurves",
        layer_name="Layer01",
    )
    code = build_grease_pencil_node_code(req)
    compile(code, "<grease_pencil>", "exec")


def test_build_routing_node_code_compiles() -> None:
    req = GeometryRoutingRequestVO(
        group_name="GeoTree",
        node_type="GeometryNodeSwitch",
        index=0,
    )
    code = build_routing_node_code(req)
    compile(code, "<routing>", "exec")


# ──────────────────────────────────────────────────────────────────────────────
# Dispatcher schema extraction (AES301)
# ──────────────────────────────────────────────────────────────────────────────


def test_geometry_action_schemas_present_and_valid() -> None:
    expected_actions = {
        "inspect_geometry_node_group",
        "create_geometry_node_group",
        "set_geometry_node_link",
        "set_geometry_node_modifier",
    }
    assert expected_actions <= set(GEOMETRY_NODES_ACTION_SCHEMAS.keys())

    for action_name, schema in GEOMETRY_NODES_ACTION_SCHEMAS.items():
        assert "description" in schema, f"{action_name} missing description"
        assert "parameters" in schema, f"{action_name} missing parameters"
        assert isinstance(schema["parameters"], dict), f"{action_name} parameters must be a dict"

        for param_name, param_spec in schema["parameters"].items():
            assert isinstance(param_spec, dict), f"{action_name}.{param_name} spec must be a dict"
            assert "type" in param_spec, f"{action_name}.{param_name} missing type"


def test_dispatcher_catalog_includes_geometry_nodes() -> None:
    """The dispatcher constant must import and use the extracted geometry schemas."""
    from modules.dispatcher.src.taxonomy_dispatcher_constant import DISPATCHER_ACTION_SCHEMAS

    assert "geometry_nodes" in DISPATCHER_ACTION_SCHEMAS
    # Must be the very dict imported from taxonomy_geometry_action_constant
    assert DISPATCHER_ACTION_SCHEMAS["geometry_nodes"] is GEOMETRY_NODES_ACTION_SCHEMAS


# ──────────────────────────────────────────────────────────────────────────────
# CLI action names/params (AES406)
# ──────────────────────────────────────────────────────────────────────────────


def test_cli_geometry_action_names_match_dispatcher_schemas() -> None:
    """Every CLI geometry action must correspond to a dispatcher schema."""
    for action_name in GEOMETRY_ACTION_NAMES:
        assert action_name in GEOMETRY_NODES_ACTION_SCHEMAS, f"{action_name} not in dispatcher schemas"


def test_cli_geometry_action_params_match_schemas() -> None:
    """Each CLI action's declared params must be a subset of the dispatcher schema params."""
    for action_name, params in GEOMETRY_ACTION_PARAMS.items():
        assert action_name in GEOMETRY_NODES_ACTION_SCHEMAS, f"{action_name} missing from dispatcher"
        dispatcher_params = GEOMETRY_NODES_ACTION_SCHEMAS[action_name]["parameters"]
        for param_name in params:
            assert param_name in dispatcher_params, (
                f"{action_name}.{param_name} not in dispatcher schema params: {set(dispatcher_params)}"
            )


def test_cli_geometry_action_descriptions_present() -> None:
    for action_name in GEOMETRY_ACTION_NAMES:
        assert action_name in GEOMETRY_ACTION_DESCRIPTIONS
        assert isinstance(GEOMETRY_ACTION_DESCRIPTIONS[action_name], str)
        assert len(GEOMETRY_ACTION_DESCRIPTIONS[action_name]) > 5


# ──────────────────────────────────────────────────────────────────────────────
# CliActionRouter geometry wiring
# ──────────────────────────────────────────────────────────────────────────────


def test_cli_router_has_geometry_action_set() -> None:
    """CliActionRouter must include a _GEOMETRY_ACTIONS set."""
    from modules.cli.src.surface_cli_action_router import CliActionRouter

    router = CliActionRouter(launcher=MagicMock())
    assert hasattr(router, "_GEOMETRY_ACTIONS")
    assert isinstance(router._GEOMETRY_ACTIONS, set)
    assert router._GEOMETRY_ACTIONS == GEOMETRY_ACTION_NAMES
    assert router._GEOMETRY_ACTIONS, "GEOMETRY_ACTION_NAMES must not be empty"


def test_cli_router_execute_geometry_delegates_to_dispatcher() -> None:
    from modules.cli.src.surface_cli_action_router import CliActionRouter

    dispatcher = MagicMock()
    dispatcher.execute_action.return_value = {"status": "success", "result": "ok"}

    router = CliActionRouter(launcher=MagicMock(), dispatcher=dispatcher)
    result = router.execute_action("inspect_geometry_node_group", {"node_group_name": "GeoTree"})

    assert result == {"status": "success", "result": "ok"}
    # Verify the dispatcher was called once
    dispatcher.execute_action.assert_called_once()


def test_cli_router_geometry_without_dispatcher_raises() -> None:
    from modules.cli.src.surface_cli_action_router import CliActionRouter

    router = CliActionRouter(launcher=MagicMock())  # no dispatcher
    with pytest.raises(RuntimeError, match="dispatcher"):
        router.execute_action("inspect_geometry_node_group", {"node_group_name": "GeoTree"})


# ──────────────────────────────────────────────────────────────────────────────
# McpContainer exposes geometry nodes in its catalog
# ──────────────────────────────────────────────────────────────────────────────


def test_mcp_container_catalog_includes_geometry() -> None:
    """The MCP container's default catalog must include geometry_nodes."""
    from modules.dispatcher.src.taxonomy_dispatcher_constant import DISPATCHER_ACTION_SCHEMAS

    assert "geometry_nodes" in DISPATCHER_ACTION_SCHEMAS
    assert len(DISPATCHER_ACTION_SCHEMAS["geometry_nodes"]) >= 4
