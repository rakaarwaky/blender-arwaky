"""Unit tests for modules/modeling Part B — round-2 fixer additions.

Covers the 10 test-persona findings from exec-review-3-test.md:
  1. orchestrator vertex-attribute misrouting (now explicit `operation` field)
  2. CREATE_LAYER with out-of-range angle_limit no longer false-positives
  3. dead-code replace branch removed (verified by code inspection + test 1)
  4. ModelingOrchestrator.execute() + ModelingContainer.get_aggregate()
  5. parse_gateway_result JSON error-payload paths
  6. create_vertex_group out-of-range index asymmetry documented
  7. symmetrize_mesh all 6 axes
  8. configure_modifier success path
  9. apply_transform with all three flags True
 10. set_object_transform scale-only partial set
"""

from __future__ import annotations

import inspect
import json
from typing import Any

import pytest

from modules.modeling.src.agent_modeling_orchestrator import ModelingOrchestrator
from modules.modeling.src.capabilities_modeling_mesh_transform_executor import (
    ModelingMeshTransformExecutor,
)
from modules.modeling.src.capabilities_modeling_modifier_executor import (
    ModelingModifierExecutor,
)
from modules.modeling.src.capabilities_modeling_object_transform_executor import (
    ModelingObjectTransformExecutor,
)
from modules.modeling.src.contract_modeling_protocol import (
    IBlenderCodeExecutorProtocol,
)
from modules.modeling.src.root_modeling_container import (
    ModelingContainer,
    create_modeling_feature,
)
from modules.modeling.src.taxonomy_modeling_constant import (
    ALLOWED_SYMMETRIZE_AXES,
)
from modules.modeling.src.taxonomy_modeling_error import ModelingError, ModelingErrorCategory
from modules.modeling.src.taxonomy_modeling_vo import (
    MeshTransformRequestVO,
    ModifierRequestVO,
    ObjectTransformRequestVO,
    UvLayoutRequestVO,
    VertexAttributeRequestVO,
)
from modules.modeling.src.utility_modeling_code_builder import parse_gateway_result
from modules.modeling.tests.conftest import FakeBlenderExecutor

# ─── Finding 1 + 4: orchestrator dispatch with explicit operation ────────────


class _RecordingExecutor(IBlenderCodeExecutorProtocol):
    """Records the last code string so tests can assert which capability ran."""

    def __init__(self) -> None:
        self.last_code: str = ""
        self.call_count: int = 0

    async def execute_blender_code(self, code: str) -> Any:
        self.last_code = code
        self.call_count += 1
        return {"object_name": "Cube", "operation": "noop", "changed": True}


class _FakeExecutor(IBlenderCodeExecutorProtocol):
    """Returns a fixed success payload without recording."""

    def __init__(self) -> None:
        self.calls: list[str] = []

    async def execute_blender_code(self, code: str) -> Any:
        self.calls.append(code)
        return {"object_name": "Cube", "operation": "ok", "changed": True}


def _make_orchestrator(ex: IBlenderCodeExecutorProtocol) -> ModelingOrchestrator:
    """Build a ModelingOrchestrator wired to the given executor."""
    from modules.modeling.src.capabilities_modeling_cleanup_executor import ModelingCleanupExecutor
    from modules.modeling.src.capabilities_modeling_inspection_executor import ModelingInspectionExecutor
    from modules.modeling.src.capabilities_modeling_modifier_executor import ModelingModifierExecutor
    from modules.modeling.src.capabilities_modeling_normals_executor import ModelingNormalsExecutor
    from modules.modeling.src.capabilities_modeling_object_transform_executor import (
        ModelingObjectTransformExecutor,
    )
    from modules.modeling.src.capabilities_modeling_primitive_executor import ModelingPrimitiveExecutor
    from modules.modeling.src.capabilities_modeling_topology_executor import ModelingTopologyExecutor
    from modules.modeling.src.capabilities_modeling_uv_layout_executor import ModelingUvLayoutExecutor
    from modules.modeling.src.capabilities_modeling_vertex_attribute_executor import (
        ModelingVertexAttributeExecutor,
    )

    return ModelingOrchestrator(
        inspection=ModelingInspectionExecutor(ex),
        primitive=ModelingPrimitiveExecutor(ex),
        topology=ModelingTopologyExecutor(ex),
        cleanup=ModelingCleanupExecutor(ex),
        normals=ModelingNormalsExecutor(ex),
        mesh_transform=ModelingMeshTransformExecutor(ex),
        object_transform=ModelingObjectTransformExecutor(ex),
        modifier=ModelingModifierExecutor(ex),
        uv_layout=ModelingUvLayoutExecutor(ex),
        vertex_attribute=ModelingVertexAttributeExecutor(ex),
    )


async def test_f1_orchestrator_routes_assign_vertex_weights_by_operation() -> None:
    ex = _FakeExecutor()
    orch = _make_orchestrator(ex)
    req = VertexAttributeRequestVO(
        object_name="Cube",
        name="Pin",
        operation="assign_vertex_weights",
        indices=(0, 1, 2),
        weight=1.0,  # weight == 1.0 previously caused misrouting
    )
    res = await orch.execute(req)
    # The response operation comes from the gateway payload; verify routing by
    # checking the generated code string contains the assign_vertex_weights branch.
    assert "assign_vertex_weights" in ex.calls[0]
    del res


async def test_f1_orchestrator_routes_create_attribute_by_operation() -> None:
    ex = _FakeExecutor()
    orch = _make_orchestrator(ex)
    req = VertexAttributeRequestVO(
        object_name="Cube",
        name="A",
        operation="create_attribute",
        domain="POINT",
        data_type="FLOAT",  # most common case that previously misrouted
    )
    res = await orch.execute(req)
    assert "create_attribute" in ex.calls[0]
    del res


async def test_f1_orchestrator_routes_create_vertex_group_by_operation() -> None:
    ex = _FakeExecutor()
    orch = _make_orchestrator(ex)
    req = VertexAttributeRequestVO(
        object_name="Cube",
        name="Pin",
        operation="create_vertex_group",
    )
    res = await orch.execute(req)
    assert "create_vertex_group" in ex.calls[0]
    del res


async def test_f4_orchestrator_dispatch_all_vo_types() -> None:
    """Exercise every dispatch path in ModelingOrchestrator.execute()."""
    ex = _FakeExecutor()
    orch = _make_orchestrator(ex)

    # Each VO type routes to the correct capability; assert call count grows
    calls_before = len(ex.calls)
    await orch.execute(VertexAttributeRequestVO(object_name="Cube", name="P", operation="create_vertex_group"))
    await orch.execute(ObjectTransformRequestVO(object_name="Cube", location=(1.0, 0.0, 0.0)))
    await orch.execute(ModifierRequestVO(object_name="Cube", modifier_type="SUBSURF", action="add"))
    await orch.execute(UvLayoutRequestVO(object_name="Cube", method="UNWRAP"))
    assert len(ex.calls) == calls_before + 4


async def test_f4_container_get_aggregate_returns_orchestrator() -> None:
    ex = _FakeExecutor()
    container = ModelingContainer(ex)
    aggregate = container.get_aggregate()
    assert isinstance(aggregate, ModelingOrchestrator)
    # Second call returns the same instance (singleton)
    assert container.get_aggregate() is aggregate


async def test_f4_container_shutdown_resets_aggregate() -> None:
    ex = _FakeExecutor()
    container = ModelingContainer(ex)
    a1 = container.get_aggregate()
    container.shutdown()
    a2 = container.get_aggregate()
    assert a1 is not a2  # rebuilt after shutdown


def test_f4_create_modeling_feature_returns_aggregate() -> None:
    ex = _FakeExecutor()
    aggregate = create_modeling_feature(ex)
    assert isinstance(aggregate, ModelingOrchestrator)


# ─── Finding 2: CREATE_LAYER with out-of-range angle_limit ──────────────────


async def test_f2_create_uv_layer_with_out_of_range_angle_limit_succeeds() -> None:
    """CREATE_LAYER does not use angle_limit; out-of-range value must not raise."""
    ex = FakeBlenderExecutor([{"object_name": "Cube", "operation": "CREATE_LAYER", "changed": True}])
    from modules.modeling.src.capabilities_modeling_uv_layout_executor import ModelingUvLayoutExecutor

    uv_cap = ModelingUvLayoutExecutor(ex)
    # angle_limit=0 is below MIN_UV_ANGLE_LIMIT=1.0 but CREATE_LAYER ignores it
    res = await uv_cap.create_uv_layer(UvLayoutRequestVO(object_name="Cube", method="CREATE_LAYER", angle_limit=0.0))
    assert res.operation == "CREATE_LAYER"


async def test_f2_create_uv_layer_with_out_of_range_island_margin_succeeds() -> None:
    """CREATE_LAYER does not use island_margin; out-of-range value must not raise."""
    ex = FakeBlenderExecutor([{"object_name": "Cube", "operation": "CREATE_LAYER", "changed": True}])
    from modules.modeling.src.capabilities_modeling_uv_layout_executor import ModelingUvLayoutExecutor

    uv_cap = ModelingUvLayoutExecutor(ex)
    res = await uv_cap.create_uv_layer(UvLayoutRequestVO(object_name="Cube", method="CREATE_LAYER", island_margin=1.5))
    assert res.operation == "CREATE_LAYER"


async def test_f2_unwrap_uv_still_rejects_out_of_range_angle_limit() -> None:
    """UNWRAP still enforces angle_limit bounds (regression guard)."""
    ex = FakeBlenderExecutor()
    from modules.modeling.src.capabilities_modeling_uv_layout_executor import ModelingUvLayoutExecutor

    uv_cap = ModelingUvLayoutExecutor(ex)
    with pytest.raises(ValueError, match="angle_limit"):
        await uv_cap.unwrap_uv(UvLayoutRequestVO(object_name="Cube", method="UNWRAP", angle_limit=0.0))
    ex.assert_not_called()


# ─── Finding 5: parse_gateway_result JSON error-payload paths ───────────────


def test_f5_gateway_result_with_value_error_payload_raises_value_error() -> None:
    payload = {"error": "Object not found: Cube", "error_type": "ValueError"}
    with pytest.raises(ValueError, match="Object not found"):
        parse_gateway_result(payload)


def test_f5_gateway_result_with_unknown_error_payload_raises_modeling_error() -> None:
    payload = {"error": "Blender crashed", "error_type": "RuntimeError"}
    with pytest.raises(ModelingError) as exc_info:
        parse_gateway_result(payload)
    assert exc_info.value.category == ModelingErrorCategory.GATEWAY_FAILURE


def test_f5_gateway_result_with_empty_error_payload_returns_data() -> None:
    payload = {"error": "", "object_name": "Cube", "changed": True}
    result = parse_gateway_result(payload)
    assert result["object_name"] == "Cube"


def test_f5_gateway_result_json_string_with_error() -> None:
    """JSON string payload carrying an error key."""
    raw = json.dumps({"error": "Bad object", "error_type": "ValueError"})
    with pytest.raises(ValueError, match="Bad object"):
        parse_gateway_result(raw)


# ─── Finding 7: symmetrize_mesh all 6 axes ──────────────────────────────────


@pytest.mark.parametrize("axis", sorted(ALLOWED_SYMMETRIZE_AXES))
async def test_f7_symmetrize_all_six_axes(axis: str) -> None:
    ex = FakeBlenderExecutor([{"object_name": "Cube", "operation": "symmetrize_mesh", "changed": True}])
    cap = ModelingMeshTransformExecutor(ex)
    res = await cap.symmetrize_mesh(MeshTransformRequestVO(object_name="Cube", operation="symmetrize_mesh", axis=axis))
    assert res.operation == "symmetrize_mesh"
    ex.assert_code(axis)


# ─── Finding 8: configure_modifier success path ─────────────────────────────


async def test_f8_configure_modifier_succeeds() -> None:
    ex = FakeBlenderExecutor([{"object_name": "Cube", "operation": "configure", "changed": True}])
    cap = ModelingModifierExecutor(ex)
    res = await cap.configure_modifier(
        ModifierRequestVO(
            object_name="Cube",
            modifier_name="SUBSURF",
            modifier_type="SUBSURF",
            action="configure",
            parameters={"levels": 3},
        )
    )
    assert res.operation == "configure"
    ex.assert_code('"levels": 3')


async def test_f8_configure_modifier_raises_on_missing_modifier() -> None:
    """The generated code raises ValueError when the modifier is not found.
    We verify the code string contains the guard clause."""
    from modules.modeling.src.utility_modeling_code_builder import build_modifier_code

    code = build_modifier_code("Cube", "configure", "MYMOD", "SUBSURF", {"levels": 2})
    compile(code, "<md>", "exec")
    assert "Modifier not found" in code


# ─── Finding 9: apply_transform with all three flags True ───────────────────


async def test_f9_apply_transform_all_flags_true() -> None:
    ex = FakeBlenderExecutor([{"object_name": "Cube", "operation": "apply_transform", "changed": True}])
    cap = ModelingObjectTransformExecutor(ex)
    res = await cap.apply_transform(
        ObjectTransformRequestVO(
            object_name="Cube",
            apply_location=True,
            apply_rotation=True,
            apply_scale=True,
        )
    )
    assert res.operation == "apply_transform"
    ex.assert_code("apply_loc = True")
    ex.assert_code("apply_rot = True")
    ex.assert_code("apply_scl = True")


# ─── Finding 10: set_object_transform scale-only partial set ────────────────


async def test_f10_set_object_transform_scale_only() -> None:
    ex = FakeBlenderExecutor([{"object_name": "Cube", "operation": "set_object_transform", "changed": True}])
    cap = ModelingObjectTransformExecutor(ex)
    res = await cap.set_object_transform(ObjectTransformRequestVO(object_name="Cube", scale=(2.0, 2.0, 2.0)))
    assert res.operation == "set_object_transform"
    ex.assert_code("loc = null")
    ex.assert_code("rot = null")
    ex.assert_code("scl = [2.0, 2.0, 2.0]")


# ─── F1 (general) regression: ORIGIN_GEOMETRY_CENTER rejected ───────────────


async def test_general_f1_origin_geometry_center_rejected_by_validator() -> None:
    """ORIGIN_GEOMETRY_CENTER is not a valid Blender origin type and must be rejected."""
    ex = FakeBlenderExecutor()
    cap = ModelingMeshTransformExecutor(ex)
    with pytest.raises(ValueError, match="Unsupported origin_type"):
        await cap.set_origin(
            MeshTransformRequestVO(object_name="Cube", operation="set_origin", origin_type="ORIGIN_GEOMETRY_CENTER")
        )
    ex.assert_not_called()


async def test_general_f1_origin_cursor_center_accepted() -> None:
    """ORIGIN_CURSOR_CENTER is a valid Blender origin type."""
    ex = FakeBlenderExecutor([{"object_name": "Cube", "operation": "set_origin", "changed": True}])
    cap = ModelingMeshTransformExecutor(ex)
    res = await cap.set_origin(
        MeshTransformRequestVO(object_name="Cube", operation="set_origin", origin_type="ORIGIN_CURSOR_CENTER")
    )
    assert res.operation == "set_origin"


# ─── F2 (general) regression: data_type enum aligned ────────────────────────


@pytest.mark.parametrize("data_type", ["BOOLEAN", "INT_VECTOR", "COLOR", "BYTE_COLOR"])
async def test_general_f2_new_data_types_accepted(data_type: str) -> None:
    from modules.modeling.src.capabilities_modeling_vertex_attribute_executor import (
        ModelingVertexAttributeExecutor,
    )

    ex = FakeBlenderExecutor([{"object_name": "Cube", "operation": "create_attribute", "changed": True}])
    cap = ModelingVertexAttributeExecutor(ex)
    res = await cap.create_attribute(
        VertexAttributeRequestVO(object_name="Cube", name="A", operation="create_attribute", data_type=data_type)
    )
    assert res.operation == "create_attribute"


# ─── F7 (general) regression: CREATE_LAYER no longer calls pack_islands ─────


def test_general_f7_create_layer_code_no_pack_islands_in_create_layer_branch() -> None:
    from modules.modeling.src.utility_modeling_code_builder import build_uv_layout_code

    code = build_uv_layout_code("Cube", "CREATE_LAYER", "UVMap", 66.0, 0.02)
    compile(code, "<uv>", "exec")
    # The CREATE_LAYER branch must be a no-op (pass), not call pack_islands.
    # The pack_islands call still exists in the PACK_ISLANDS branch, so check
    # that the CREATE_LAYER elif body is "pass".
    lines = code.split("\n")
    for i, line in enumerate(lines):
        if "method == 'CREATE_LAYER'" in line:
            assert i + 1 < len(lines) and lines[i + 1].strip() == "pass", (
                f"CREATE_LAYER branch should be 'pass', got: {lines[i + 1]!r}"
            )
            break
    else:
        pytest.fail("CREATE_LAYER branch not found in generated code")


def test_general_f7_pack_islands_code_still_calls_pack_islands() -> None:
    from modules.modeling.src.utility_modeling_code_builder import build_uv_layout_code

    code = build_uv_layout_code("Cube", "PACK_ISLANDS", "UVMap", 66.0, 0.02)
    compile(code, "<uv>", "exec")
    assert "pack_islands" in code


# ─── F5 (general) regression: modifier code no longer has tautological map ──


def test_general_f5_modifier_code_has_no_tautological_map() -> None:
    from modules.modeling.src.utility_modeling_code_builder import build_modifier_code

    code = build_modifier_code("Cube", "add", "SUBSURF", "SUBSURF", {"levels": 2})
    compile(code, "<md>", "exec")
    assert "type_map" not in code
    assert "btype = mod_type" in code


# ─── F6 (general) regression: no function-local math import ────────────────


def test_general_f6_no_function_local_math_import() -> None:
    from modules.modeling.src import utility_modeling_code_builder as ub

    src = inspect.getsource(ub)
    # The module-level import must be present
    assert "import math" in src
    # No function-local 'import math as _math'
    assert "import math as _math" not in src


# ─── F10 (general) regression: shutdown is thread-safe ──────────────────────


def test_general_f10_shutdown_uses_lock() -> None:
    from modules.modeling.src.root_modeling_container import ModelingContainer

    src = inspect.getsource(ModelingContainer.shutdown)
    assert "self._lock" in src
    assert "with self._lock" in src
