"""Unit tests for modules/modeling Part B (FR-Modeling-006..010)."""

from __future__ import annotations

import math
from typing import Any

import pytest

from modules.modeling.src.capabilities_modeling_mesh_transform_executor import (
    ModelingMeshTransformExecutor,
)
from modules.modeling.src.capabilities_modeling_modifier_executor import (
    ModelingModifierExecutor,
)
from modules.modeling.src.capabilities_modeling_object_transform_executor import (
    ModelingObjectTransformExecutor,
)
from modules.modeling.src.capabilities_modeling_uv_layout_executor import (
    ModelingUvLayoutExecutor,
)
from modules.modeling.src.capabilities_modeling_vertex_attribute_executor import (
    ModelingVertexAttributeExecutor,
)
from modules.modeling.src.taxonomy_modeling_constant import (
    MAX_ARRAY_COUNT,
    MAX_SOLIDIFY_THICKNESS,
    MAX_SUBSURF_LEVELS,
    MAX_UV_ANGLE_LIMIT,
    MAX_UV_ISLAND_MARGIN,
    MAX_VERTEX_WEIGHT,
    MIN_ARRAY_COUNT,
    MIN_SOLIDIFY_THICKNESS,
    MIN_SUBSURF_LEVELS,
    MIN_UV_ANGLE_LIMIT,
    MIN_UV_ISLAND_MARGIN,
    MIN_VERTEX_WEIGHT,
)
from modules.modeling.src.taxonomy_modeling_error import ModelingError, ModelingErrorCategory
from modules.modeling.src.taxonomy_modeling_vo import (
    MeshTransformRequestVO,
    ModifierRequestVO,
    ObjectTransformRequestVO,
    UvLayoutRequestVO,
    VertexAttributeRequestVO,
)
from modules.modeling.src.utility_modeling_code_builder import (
    build_mesh_transform_code,
    build_modifier_code,
    build_object_transform_code,
    build_uv_layout_code,
    build_vertex_attribute_code,
)
from modules.modeling.tests.conftest import FakeBlenderExecutor

# ─── FR-Modeling-006: Mesh Transform ────────────────────────────────────────


async def test_fr_006_transform_geometry_succeeds() -> None:
    ex = FakeBlenderExecutor([{"object_name": "Cube", "operation": "transform_geometry", "changed": True}])
    cap = ModelingMeshTransformExecutor(ex)
    res = await cap.transform_geometry(
        MeshTransformRequestVO(object_name="Cube", operation="transform_geometry", vector=(1.0, 2.0, 3.0))
    )
    assert res.object_name == "Cube"
    assert res.operation == "transform_geometry"
    assert res.changed is True
    ex.assert_code("transform_geometry")


async def test_fr_006_set_origin_succeeds() -> None:
    ex = FakeBlenderExecutor([{"object_name": "Cube", "operation": "set_origin", "changed": True}])
    cap = ModelingMeshTransformExecutor(ex)
    res = await cap.set_origin(MeshTransformRequestVO(object_name="Cube", operation=""))
    assert res.operation == "set_origin"
    ex.assert_code("ORIGIN_GEOMETRY")


async def test_fr_006_symmetrize_mesh_succeeds() -> None:
    ex = FakeBlenderExecutor([{"object_name": "Cube", "operation": "symmetrize_mesh", "changed": True}])
    cap = ModelingMeshTransformExecutor(ex)
    res = await cap.symmetrize_mesh(MeshTransformRequestVO(object_name="Cube", operation="", axis="POSITIVE_X"))
    assert res.operation == "symmetrize_mesh"
    ex.assert_code("POSITIVE_X")


async def test_fr_006_rejects_operation_mismatch() -> None:
    ex = FakeBlenderExecutor()
    cap = ModelingMeshTransformExecutor(ex)
    with pytest.raises(ValueError, match="Expected operation"):
        await cap.set_origin(MeshTransformRequestVO(object_name="Cube", operation="transform_geometry"))
    ex.assert_not_called()


@pytest.mark.parametrize("bad_op", ["rotate", "scale_only", "UNKNOWN"])
async def test_fr_006_rejects_unsupported_operation(bad_op: str) -> None:
    ex = FakeBlenderExecutor()
    cap = ModelingMeshTransformExecutor(ex)
    with pytest.raises(ValueError, match="Expected operation"):
        await cap.transform_geometry(
            MeshTransformRequestVO(object_name="Cube", operation=bad_op, vector=(1.0, 0.0, 0.0))
        )
    ex.assert_not_called()


@pytest.mark.parametrize("bad_axis", ["POSITIVE_W", "LEFT", ""])
async def test_fr_006_rejects_invalid_symmetrize_axis(bad_axis: str) -> None:
    ex = FakeBlenderExecutor()
    cap = ModelingMeshTransformExecutor(ex)
    with pytest.raises(ValueError, match="axis"):
        await cap.symmetrize_mesh(
            MeshTransformRequestVO(object_name="Cube", operation="symmetrize_mesh", axis=bad_axis)
        )
    ex.assert_not_called()


async def test_fr_006_rejects_non_finite_vector() -> None:
    ex = FakeBlenderExecutor()
    cap = ModelingMeshTransformExecutor(ex)
    with pytest.raises(ValueError, match="finite"):
        await cap.transform_geometry(
            MeshTransformRequestVO(object_name="Cube", operation="transform_geometry", vector=(math.nan, 0.0, 0.0))
        )
    ex.assert_not_called()


async def test_fr_006_rejects_zero_vector_on_transform() -> None:
    ex = FakeBlenderExecutor()
    cap = ModelingMeshTransformExecutor(ex)
    with pytest.raises(ValueError, match="non-zero"):
        await cap.transform_geometry(
            MeshTransformRequestVO(object_name="Cube", operation="transform_geometry", vector=(0.0, 0.0, 0.0))
        )
    ex.assert_not_called()


# ─── FR-Modeling-007: Object Transform ──────────────────────────────────────


async def test_fr_007_set_object_transform_succeeds() -> None:
    ex = FakeBlenderExecutor([{"object_name": "Cube", "operation": "set_object_transform", "changed": True}])
    cap = ModelingObjectTransformExecutor(ex)
    res = await cap.set_object_transform(
        ObjectTransformRequestVO(
            object_name="Cube", location=(1.0, 2.0, 3.0), rotation=(0.0, 0.0, 45.0), scale=(2.0, 2.0, 2.0)
        )
    )
    assert res.operation == "set_object_transform"
    assert res.changed is True
    ex.assert_code("loc = [1.0, 2.0, 3.0]")
    ex.assert_code("rot = [0.0, 0.0, 0.7853981633974483]")


async def test_fr_007_apply_transform_succeeds() -> None:
    ex = FakeBlenderExecutor([{"object_name": "Cube", "operation": "apply_transform", "changed": True}])
    cap = ModelingObjectTransformExecutor(ex)
    res = await cap.apply_transform(
        ObjectTransformRequestVO(object_name="Cube", apply_location=True, apply_rotation=True, apply_scale=False)
    )
    assert res.operation == "apply_transform"
    ex.assert_code("apply_scl = False")


async def test_fr_007_rejects_set_with_no_component() -> None:
    ex = FakeBlenderExecutor()
    cap = ModelingObjectTransformExecutor(ex)
    with pytest.raises(ValueError, match="at least one"):
        await cap.set_object_transform(ObjectTransformRequestVO(object_name="Cube"))
    ex.assert_not_called()


@pytest.mark.parametrize("bad_location", [None, [(1.0, 2.0)], [(1.0, 2.0, 3.0, 4.0)]])
async def test_fr_007_rejects_invalid_location_shape(bad_location: Any) -> None:
    ex = FakeBlenderExecutor()
    cap = ModelingObjectTransformExecutor(ex)
    with pytest.raises(ValueError, match="exactly 3|location"):
        await cap.set_object_transform(ObjectTransformRequestVO(object_name="Cube", location=bad_location))
    ex.assert_not_called()


async def test_fr_007_rejects_non_finite_scale() -> None:
    ex = FakeBlenderExecutor()
    cap = ModelingObjectTransformExecutor(ex)
    with pytest.raises(ValueError, match="finite"):
        await cap.set_object_transform(ObjectTransformRequestVO(object_name="Cube", scale=(math.inf, 1.0, 1.0)))
    ex.assert_not_called()


async def test_fr_007_rejects_zero_scale() -> None:
    ex = FakeBlenderExecutor()
    cap = ModelingObjectTransformExecutor(ex)
    with pytest.raises(ValueError, match="zero"):
        await cap.set_object_transform(ObjectTransformRequestVO(object_name="Cube", scale=(0.0, 0.0, 0.0)))
    ex.assert_not_called()


# ─── FR-Modeling-008: Modifier ───────────────────────────────────────────────


async def test_fr_008_add_subsurf_modifier_succeeds() -> None:
    ex = FakeBlenderExecutor([{"object_name": "Cube", "operation": "add", "changed": True}])
    cap = ModelingModifierExecutor(ex)
    res = await cap.add_modifier(
        ModifierRequestVO(
            object_name="Cube", modifier_name="", modifier_type="SUBSURF", action="add", parameters={"levels": 2}
        )
    )
    assert res.operation == "add"
    ex.assert_code("SUBSURF")
    ex.assert_code('"levels": 2')


@pytest.mark.parametrize("levels", [MIN_SUBSURF_LEVELS, MAX_SUBSURF_LEVELS])
async def test_fr_008_accepts_subsurf_levels_boundaries(levels: int) -> None:
    ex = FakeBlenderExecutor([{"object_name": "Cube", "operation": "add", "changed": True}])
    cap = ModelingModifierExecutor(ex)
    res = await cap.add_modifier(
        ModifierRequestVO(object_name="Cube", modifier_type="SUBSURF", action="add", parameters={"levels": levels})
    )
    assert res.changed is True


async def test_fr_008_rejects_subsurf_levels_over_max() -> None:
    ex = FakeBlenderExecutor()
    cap = ModelingModifierExecutor(ex)
    with pytest.raises(ValueError, match="levels"):
        await cap.add_modifier(
            ModifierRequestVO(object_name="Cube", modifier_type="SUBSURF", action="add", parameters={"levels": 7})
        )
    ex.assert_not_called()


@pytest.mark.parametrize("count", [MIN_ARRAY_COUNT, MAX_ARRAY_COUNT])
async def test_fr_008_accepts_array_count_boundaries(count: int) -> None:
    ex = FakeBlenderExecutor([{"object_name": "Cube", "operation": "add", "changed": True}])
    cap = ModelingModifierExecutor(ex)
    res = await cap.add_modifier(
        ModifierRequestVO(object_name="Cube", modifier_type="ARRAY", action="add", parameters={"count": count})
    )
    assert res.changed is True


async def test_fr_008_rejects_array_count_over_max() -> None:
    ex = FakeBlenderExecutor()
    cap = ModelingModifierExecutor(ex)
    with pytest.raises(ValueError, match="count"):
        await cap.add_modifier(
            ModifierRequestVO(object_name="Cube", modifier_type="ARRAY", action="add", parameters={"count": 1001})
        )
    ex.assert_not_called()


@pytest.mark.parametrize("thickness", [MIN_SOLIDIFY_THICKNESS, MAX_SOLIDIFY_THICKNESS])
async def test_fr_008_accepts_solidify_thickness_boundaries(thickness: float) -> None:
    ex = FakeBlenderExecutor([{"object_name": "Cube", "operation": "add", "changed": True}])
    cap = ModelingModifierExecutor(ex)
    res = await cap.add_modifier(
        ModifierRequestVO(
            object_name="Cube", modifier_type="SOLIDIFY", action="add", parameters={"thickness": thickness}
        )
    )
    assert res.changed is True


async def test_fr_008_rejects_unsupported_modifier_type() -> None:
    ex = FakeBlenderExecutor()
    cap = ModelingModifierExecutor(ex)
    with pytest.raises(ValueError, match="Unsupported modifier_type"):
        await cap.add_modifier(ModifierRequestVO(object_name="Cube", modifier_type="DISPLACE", action="add"))
    ex.assert_not_called()


async def test_fr_008_apply_and_remove_succeed() -> None:
    ex = FakeBlenderExecutor(
        [
            {"object_name": "Cube", "operation": "apply", "changed": True},
            {"object_name": "Cube", "operation": "remove", "changed": True},
        ]
    )
    cap = ModelingModifierExecutor(ex)
    apply_req = ModifierRequestVO(object_name="Cube", modifier_name="SUBSURF", modifier_type="SUBSURF", action="apply")
    remove_req = ModifierRequestVO(
        object_name="Cube", modifier_name="SUBSURF", modifier_type="SUBSURF", action="remove"
    )
    assert (await cap.apply_modifier(apply_req)).operation == "apply"
    assert (await cap.remove_modifier(remove_req)).operation == "remove"


async def test_fr_008_rejects_unsupported_action() -> None:
    ex = FakeBlenderExecutor()
    cap = ModelingModifierExecutor(ex)
    with pytest.raises(ValueError, match="Unsupported modifier action"):
        await cap.add_modifier(ModifierRequestVO(object_name="Cube", action="toggle"))
    ex.assert_not_called()


# ─── FR-Modeling-009: UV Layout ──────────────────────────────────────────────


async def test_fr_009_unwrap_uv_succeeds() -> None:
    ex = FakeBlenderExecutor([{"object_name": "Cube", "operation": "UNWRAP", "changed": True}])
    cap = ModelingUvLayoutExecutor(ex)
    res = await cap.unwrap_uv(UvLayoutRequestVO(object_name="Cube", method="UNWRAP"))
    assert res.operation == "UNWRAP"
    ex.assert_code("UNWRAP")


@pytest.mark.parametrize("angle_limit", [MIN_UV_ANGLE_LIMIT, MAX_UV_ANGLE_LIMIT])
async def test_fr_009_accepts_angle_limit_boundaries(angle_limit: float) -> None:
    ex = FakeBlenderExecutor([{"object_name": "Cube", "operation": "SMART_PROJECT", "changed": True}])
    cap = ModelingUvLayoutExecutor(ex)
    res = await cap.unwrap_uv(UvLayoutRequestVO(object_name="Cube", method="SMART_PROJECT", angle_limit=angle_limit))
    assert res.changed is True
    ex.assert_code(f"angle_limit = {angle_limit}")


async def test_fr_009_rejects_angle_limit_over_max() -> None:
    ex = FakeBlenderExecutor()
    cap = ModelingUvLayoutExecutor(ex)
    with pytest.raises(ValueError, match="angle_limit"):
        await cap.unwrap_uv(UvLayoutRequestVO(object_name="Cube", method="SMART_PROJECT", angle_limit=90.0))
    ex.assert_not_called()


@pytest.mark.parametrize("margin", [MIN_UV_ISLAND_MARGIN, MAX_UV_ISLAND_MARGIN])
async def test_fr_009_accepts_island_margin_boundaries(margin: float) -> None:
    ex = FakeBlenderExecutor([{"object_name": "Cube", "operation": "PACK_ISLANDS", "changed": True}])
    cap = ModelingUvLayoutExecutor(ex)
    res = await cap.pack_uv_islands(UvLayoutRequestVO(object_name="Cube", method="PACK_ISLANDS", island_margin=margin))
    assert res.operation == "PACK_ISLANDS"
    ex.assert_code(f"island_margin = {margin}")


async def test_fr_009_create_uv_layer_succeeds() -> None:
    ex = FakeBlenderExecutor([{"object_name": "Cube", "operation": "CREATE_LAYER", "changed": True}])
    cap = ModelingUvLayoutExecutor(ex)
    res = await cap.create_uv_layer(UvLayoutRequestVO(object_name="Cube", method="CREATE_LAYER", uv_layer_name="UVMap"))
    assert res.operation == "CREATE_LAYER"
    ex.assert_code('uv_layer_name = "UVMap"')


async def test_fr_009_rejects_unsupported_method() -> None:
    ex = FakeBlenderExecutor()
    cap = ModelingUvLayoutExecutor(ex)
    with pytest.raises(ValueError, match="Unsupported UV method"):
        await cap.unwrap_uv(UvLayoutRequestVO(object_name="Cube", method="LIGHT_TABLE"))
    ex.assert_not_called()


async def test_fr_009_rejects_empty_layer_name() -> None:
    ex = FakeBlenderExecutor()
    cap = ModelingUvLayoutExecutor(ex)
    with pytest.raises(ValueError, match="uv_layer_name"):
        await cap.create_uv_layer(UvLayoutRequestVO(object_name="Cube", method="CREATE_LAYER", uv_layer_name=""))
    ex.assert_not_called()


# ─── FR-Modeling-010: Vertex Attribute ───────────────────────────────────────


async def test_fr_010_create_vertex_group_succeeds() -> None:
    ex = FakeBlenderExecutor([{"object_name": "Cube", "operation": "create_vertex_group", "changed": True}])
    cap = ModelingVertexAttributeExecutor(ex)
    res = await cap.create_vertex_group(VertexAttributeRequestVO(object_name="Cube", name="Pin"))
    assert res.operation == "create_vertex_group"
    ex.assert_code('"create_vertex_group"')


async def test_fr_010_assign_vertex_weights_succeeds() -> None:
    ex = FakeBlenderExecutor([{"object_name": "Cube", "operation": "assign_vertex_weights", "changed": True}])
    cap = ModelingVertexAttributeExecutor(ex)
    res = await cap.assign_vertex_weights(
        VertexAttributeRequestVO(object_name="Cube", name="Pin", indices=(0, 1, 2), weight=0.5)
    )
    assert res.operation == "assign_vertex_weights"
    ex.assert_code("(0, 1, 2)")
    ex.assert_code("0.5")


@pytest.mark.parametrize("weight", [MIN_VERTEX_WEIGHT, MAX_VERTEX_WEIGHT])
async def test_fr_010_accepts_weight_boundaries(weight: float) -> None:
    ex = FakeBlenderExecutor([{"object_name": "Cube", "operation": "assign_vertex_weights", "changed": True}])
    cap = ModelingVertexAttributeExecutor(ex)
    res = await cap.assign_vertex_weights(
        VertexAttributeRequestVO(object_name="Cube", name="Pin", indices=(0,), weight=weight)
    )
    assert res.changed is True
    ex.assert_code(f"weight = {weight}")


async def test_fr_010_rejects_weight_over_max() -> None:
    ex = FakeBlenderExecutor()
    cap = ModelingVertexAttributeExecutor(ex)
    with pytest.raises(ValueError, match="weight"):
        await cap.assign_vertex_weights(
            VertexAttributeRequestVO(object_name="Cube", name="Pin", indices=(0,), weight=1.5)
        )
    ex.assert_not_called()


async def test_fr_010_create_attribute_succeeds() -> None:
    ex = FakeBlenderExecutor([{"object_name": "Cube", "operation": "create_attribute", "changed": True}])
    cap = ModelingVertexAttributeExecutor(ex)
    res = await cap.create_attribute(
        VertexAttributeRequestVO(object_name="Cube", name="MyAttr", domain="FACE", data_type="INT")
    )
    assert res.operation == "create_attribute"
    ex.assert_code('"FACE"')
    ex.assert_code('"INT"')


@pytest.mark.parametrize("bad_domain", ["VERTEX", "UNKNOWN", ""])
async def test_fr_010_rejects_invalid_domain(bad_domain: str) -> None:
    ex = FakeBlenderExecutor()
    cap = ModelingVertexAttributeExecutor(ex)
    with pytest.raises(ValueError, match="domain"):
        await cap.create_attribute(VertexAttributeRequestVO(object_name="Cube", name="A", domain=bad_domain))
    ex.assert_not_called()


@pytest.mark.parametrize("bad_dtype", ["DOUBLE", "STRING", ""])
async def test_fr_010_rejects_invalid_data_type(bad_dtype: str) -> None:
    ex = FakeBlenderExecutor()
    cap = ModelingVertexAttributeExecutor(ex)
    with pytest.raises(ValueError, match="data_type"):
        await cap.create_attribute(VertexAttributeRequestVO(object_name="Cube", name="A", data_type=bad_dtype))
    ex.assert_not_called()


async def test_fr_010_rejects_negative_index() -> None:
    ex = FakeBlenderExecutor()
    cap = ModelingVertexAttributeExecutor(ex)
    with pytest.raises(ValueError, match="non-negative"):
        await cap.assign_vertex_weights(
            VertexAttributeRequestVO(object_name="Cube", name="Pin", indices=(-1,), weight=0.5)
        )
    ex.assert_not_called()


async def test_fr_010_rejects_empty_attribute_name() -> None:
    ex = FakeBlenderExecutor()
    cap = ModelingVertexAttributeExecutor(ex)
    with pytest.raises(ValueError, match="attribute name"):
        await cap.create_attribute(VertexAttributeRequestVO(object_name="Cube", name=""))
    ex.assert_not_called()


# ─── Gateway failure propagation ─────────────────────────────────────────────


@pytest.mark.parametrize(
    ("executor_cls", "op", "req"),
    [
        (
            ModelingMeshTransformExecutor,
            "transform_geometry",
            MeshTransformRequestVO(object_name="Cube", operation="transform_geometry", vector=(1.0, 0.0, 0.0)),
        ),
        (
            ModelingObjectTransformExecutor,
            "set_object_transform",
            ObjectTransformRequestVO(object_name="Cube", location=(1.0, 1.0, 1.0)),
        ),
        (
            ModelingModifierExecutor,
            "add_modifier",
            ModifierRequestVO(object_name="Cube", modifier_type="SUBSURF", action="add"),
        ),
        (ModelingUvLayoutExecutor, "unwrap_uv", UvLayoutRequestVO(object_name="Cube", method="UNWRAP")),
        (
            ModelingVertexAttributeExecutor,
            "create_vertex_group",
            VertexAttributeRequestVO(object_name="Cube", name="Pin"),
        ),
    ],
)
async def test_part_b_gateway_failure_raises_modeling_error(executor_cls: type, op: str, req: Any) -> None:
    ex = FakeBlenderExecutor([ConnectionError("socket closed")])
    cap = executor_cls(ex)
    with pytest.raises(ModelingError, match="Gateway execution failed") as exc_info:
        if "transform_geometry" in op:
            await cap.transform_geometry(req)
        elif "set_object_transform" in op:
            await cap.set_object_transform(req)
        elif "add_modifier" in op:
            await cap.add_modifier(req)
        elif "unwrap_uv" in op:
            await cap.unwrap_uv(req)
        else:
            await cap.create_vertex_group(req)
    assert exc_info.value.category == ModelingErrorCategory.GATEWAY_FAILURE


# ─── Code builder output verification ────────────────────────────────────────


def test_part_b_code_builders_emit_valid_python() -> None:
    mt = build_mesh_transform_code("Cube", "transform_geometry", (1.0, 2.0, 3.0), "ORIGIN_GEOMETRY", "NEGATIVE_X")
    compile(mt, "<mt>", "exec")
    assert '"transform_geometry"' in mt
    assert "(1.0, 2.0, 3.0)" in mt

    ot = build_object_transform_code(
        "Cube", "set_object_transform", location=(1.0, 2.0, 3.0), rotation=(0.0, 0.0, 45.0)
    )
    compile(ot, "<ot>", "exec")
    assert "loc = [1.0, 2.0, 3.0]" in ot

    md = build_modifier_code("Cube", "add", "SUBSURF", "SUBSURF", {"levels": 2})
    compile(md, "<md>", "exec")
    assert '"SUBSURF"' in md
    assert '"levels": 2' in md

    uv = build_uv_layout_code("Cube", "UNWRAP", "UVMap", 66.0, 0.02)
    compile(uv, "<uv>", "exec")
    assert '"UNWRAP"' in uv
    assert "66.0" in uv

    va = build_vertex_attribute_code("Cube", "create_vertex_group", "Pin", "POINT", "FLOAT", (0, 1), 0.5)
    compile(va, "<va>", "exec")
    assert '"create_vertex_group"' in va
    assert "(0, 1)" in va
