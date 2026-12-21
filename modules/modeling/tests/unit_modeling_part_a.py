"""Unit tests for modules/modeling Part A (FR-Modeling-001..005)."""

from __future__ import annotations

import json
import math
from types import SimpleNamespace
from typing import Any

import pytest

from modules.modeling.src.capabilities_modeling_cleanup_executor import ModelingCleanupExecutor
from modules.modeling.src.capabilities_modeling_inspection_executor import ModelingInspectionExecutor
from modules.modeling.src.capabilities_modeling_normals_executor import ModelingNormalsExecutor
from modules.modeling.src.capabilities_modeling_primitive_executor import ModelingPrimitiveExecutor
from modules.modeling.src.capabilities_modeling_topology_executor import ModelingTopologyExecutor
from modules.modeling.src.taxonomy_modeling_constant import (
    MAX_AUTO_SMOOTH_ANGLE,
    MAX_MERGE_DISTANCE,
    MAX_PRIMITIVE_SEGMENTS,
    MAX_PRIMITIVE_SIZE,
    MIN_AUTO_SMOOTH_ANGLE,
    MIN_MERGE_DISTANCE,
    MIN_PRIMITIVE_SEGMENTS,
    MIN_PRIMITIVE_SIZE,
)
from modules.modeling.src.taxonomy_modeling_error import ModelingError, ModelingErrorCategory
from modules.modeling.src.taxonomy_modeling_vo import (
    MeshCleanupRequestVO,
    MeshInspectionRequestVO,
    MeshNormalsRequestVO,
    PrimitiveCreationRequestVO,
    TopologyEditRequestVO,
)
from modules.modeling.src.utility_modeling_code_builder import (
    build_mesh_cleanup_code,
    build_mesh_inspection_code,
    build_normals_code,
    build_primitive_creation_code,
    build_topology_edit_code,
    parse_gateway_result,
)
from modules.modeling.src.utility_modeling_validation import (
    validate_cleanup_request,
    validate_finite_vector3,
    validate_inspection_limit,
    validate_normals_request,
    validate_object_name,
    validate_primitive_request,
    validate_topology_request,
)
from modules.modeling.tests.conftest import FakeBlenderExecutor

# ─── FR-Modeling-001: Mesh Inspection ────────────────────────────────────────


async def test_fr_001_get_statistics_returns_mesh_inspection_vo() -> None:
    ex = FakeBlenderExecutor(
        [
            {
                "object_name": "Cube",
                "vertex_count": 8,
                "edge_count": 12,
                "polygon_count": 6,
                "triangle_count": 12,
                "bounds_min": [-1.0, -1.0, -1.0],
                "bounds_max": [1.0, 1.0, 1.0],
                "manifold_edge_count": 12,
                "non_manifold_edge_count": 0,
                "valid": True,
                "issues": [],
            }
        ]
    )
    cap = ModelingInspectionExecutor(ex)
    res = await cap.get_statistics(MeshInspectionRequestVO(object_name="Cube"))
    assert res.object_name == "Cube"
    assert res.vertex_count == 8
    assert res.polygon_count == 6
    assert res.triangle_count == 12
    assert res.valid is True
    assert ex.was_called()
    assert len(ex.calls) == 1


async def test_fr_001_validate_mesh_parses_json_output_attribute() -> None:
    payload = json.dumps(
        {
            "object_name": "BrokenMesh",
            "vertex_count": 4,
            "edge_count": 3,
            "polygon_count": 1,
            "valid": False,
            "issues": ["non_manifold_edges:1"],
        }
    )
    ex = FakeBlenderExecutor([SimpleNamespace(output=payload)])
    cap = ModelingInspectionExecutor(ex)
    res = await cap.validate_mesh(MeshInspectionRequestVO(object_name="BrokenMesh", limit=50))
    assert res.valid is False
    assert res.issues == ("non_manifold_edges:1",)


@pytest.mark.parametrize("bad_limit", [0, -1, 1001, True])
async def test_fr_001_rejects_out_of_bounds_limit(bad_limit: int) -> None:
    ex = FakeBlenderExecutor()
    cap = ModelingInspectionExecutor(ex)
    with pytest.raises(ValueError, match="limit"):
        await cap.get_statistics(MeshInspectionRequestVO(object_name="Cube", limit=bad_limit))
    ex.assert_not_called()


@pytest.mark.parametrize("bad_name", ["", "   ", None, 123])
async def test_fr_001_rejects_invalid_object_name(bad_name: Any) -> None:
    ex = FakeBlenderExecutor()
    cap = ModelingInspectionExecutor(ex)
    with pytest.raises(ValueError, match="object_name"):
        await cap.get_statistics(MeshInspectionRequestVO(object_name=bad_name))
    ex.assert_not_called()


@pytest.mark.parametrize(
    "bad_payload",
    [
        {"vertex_count": None},
        {"vertex_count": "not_an_int"},
        {"bounds_min": None},
        {"bounds_min": 1.0},
        {"bounds_min": [1.0, 2.0]},
        {"bounds_max": ["x", 0.0, 0.0]},
        {"issues": None},
        {"issues": "not_a_sequence"},
    ],
)
async def test_fr_001_malformed_gateway_payload_raises_modeling_error(bad_payload: dict[str, Any]) -> None:
    ex = FakeBlenderExecutor([bad_payload])
    cap = ModelingInspectionExecutor(ex)
    with pytest.raises(ModelingError, match="Malformed gateway payload") as exc_info:
        await cap.get_statistics(MeshInspectionRequestVO(object_name="Cube"))
    assert exc_info.value.category == ModelingErrorCategory.GATEWAY_FAILURE


async def test_fr_001_non_mesh_or_missing_raises_value_error() -> None:
    ex = FakeBlenderExecutor([ValueError("Object is not a MESH: Cam")])
    cap = ModelingInspectionExecutor(ex)
    with pytest.raises(ValueError, match="not a MESH"):
        await cap.get_statistics(MeshInspectionRequestVO(object_name="Cam"))


async def test_fr_001_gateway_failure_raises_modeling_error() -> None:
    ex = FakeBlenderExecutor([ConnectionError("socket closed")])
    cap = ModelingInspectionExecutor(ex)
    with pytest.raises(ModelingError, match="Gateway execution failed") as exc_info:
        await cap.get_statistics(MeshInspectionRequestVO(object_name="Cube"))
    assert exc_info.value.category == ModelingErrorCategory.GATEWAY_FAILURE


# ─── FR-Modeling-002: Primitive Creation ─────────────────────────────────────


async def test_fr_002_create_primitive_cube_succeeds() -> None:
    ex = FakeBlenderExecutor(
        [
            {
                "object_name": "MyCube",
                "operation": "create_primitive",
                "changed": True,
                "vertex_count": 8,
                "face_count": 6,
            }
        ]
    )
    cap = ModelingPrimitiveExecutor(ex)
    res = await cap.create_primitive(PrimitiveCreationRequestVO(primitive_type="cube", name="MyCube", size=2.0))
    assert res.object_name == "MyCube"
    assert res.changed is True
    assert res.vertex_count == 8
    ex.assert_code("primitive_cube_add")


@pytest.mark.parametrize(
    ("ptype", "expected_op"),
    [
        ("EMPTY", "bpy.ops.object.empty_add(radius=size / 2.0, location=loc)"),
        ("LIGHT", "bpy.ops.object.light_add(type='POINT', radius=size / 2.0, location=loc)"),
        ("CAMERA", "bpy.ops.object.camera_add(location=loc)"),
    ],
)
async def test_fr_002_create_scene_primitives_empty_light_camera(ptype: str, expected_op: str) -> None:
    ex = FakeBlenderExecutor([{"object_name": ptype.title(), "operation": "create_primitive", "changed": True}])
    cap = ModelingPrimitiveExecutor(ex)
    res = await cap.create_primitive(PrimitiveCreationRequestVO(primitive_type=ptype, size=2.0))
    assert res.vertex_count is None
    assert res.face_count is None
    ex.assert_code(expected_op)


@pytest.mark.parametrize("size", [MIN_PRIMITIVE_SIZE, MAX_PRIMITIVE_SIZE])
async def test_fr_002_accepts_size_boundaries(size: float) -> None:
    ex = FakeBlenderExecutor([{"object_name": "Cube", "operation": "create_primitive", "changed": True}])
    cap = ModelingPrimitiveExecutor(ex)
    res = await cap.create_primitive(PrimitiveCreationRequestVO(primitive_type="CUBE", size=size))
    assert res.changed is True


@pytest.mark.parametrize("segments", [MIN_PRIMITIVE_SEGMENTS, MAX_PRIMITIVE_SEGMENTS])
async def test_fr_002_accepts_segments_boundaries(segments: int) -> None:
    ex = FakeBlenderExecutor([{"object_name": "Sphere", "operation": "create_primitive", "changed": True}])
    cap = ModelingPrimitiveExecutor(ex)
    res = await cap.create_primitive(PrimitiveCreationRequestVO(primitive_type="SPHERE", segments=segments))
    assert res.changed is True


async def test_fr_002_rejects_unsupported_primitive_type() -> None:
    ex = FakeBlenderExecutor()
    cap = ModelingPrimitiveExecutor(ex)
    with pytest.raises(ValueError, match="Unsupported primitive_type"):
        await cap.create_primitive(PrimitiveCreationRequestVO(primitive_type="PYRAMID"))
    ex.assert_not_called()


@pytest.mark.parametrize("segments", [1, 2, 513])
async def test_fr_002_rejects_invalid_segments(segments: int) -> None:
    ex = FakeBlenderExecutor()
    cap = ModelingPrimitiveExecutor(ex)
    with pytest.raises(ValueError, match="segments"):
        await cap.create_primitive(PrimitiveCreationRequestVO(primitive_type="SPHERE", segments=segments))
    ex.assert_not_called()


@pytest.mark.parametrize("size", [0.0, -1.0, 20000.0, math.nan])
async def test_fr_002_rejects_invalid_size(size: float) -> None:
    ex = FakeBlenderExecutor()
    cap = ModelingPrimitiveExecutor(ex)
    with pytest.raises(ValueError, match="size"):
        await cap.create_primitive(PrimitiveCreationRequestVO(primitive_type="CUBE", size=size))
    ex.assert_not_called()


# ─── FR-Modeling-003: Topology ───────────────────────────────────────────────


async def test_fr_003_subdivide_increases_face_count() -> None:
    ex = FakeBlenderExecutor(
        [{"object_name": "Cube", "operation": "subdivide", "changed": True, "vertex_count": 26, "face_count": 24}]
    )
    cap = ModelingTopologyExecutor(ex)
    res = await cap.subdivide(TopologyEditRequestVO(object_name="Cube", operation="subdivide", cuts=2))
    assert res.changed is True
    assert res.face_count == 24
    ex.assert_code("cuts = 2")
    ex.assert_code("bpy.ops.mesh.subdivide(number_cuts=cuts)")


async def test_fr_003_extrude_inset_bevel_bridge() -> None:
    ex = FakeBlenderExecutor(
        [
            {"object_name": "Cube", "operation": "extrude", "changed": True},
            {"object_name": "Cube", "operation": "inset", "changed": True},
            {"object_name": "Cube", "operation": "bevel", "changed": True},
            {"object_name": "Cube", "operation": "bridge_loops", "changed": True},
        ]
    )
    cap = ModelingTopologyExecutor(ex)
    assert (await cap.extrude(TopologyEditRequestVO(object_name="Cube", operation=""))).operation == "extrude"
    assert (await cap.inset(TopologyEditRequestVO(object_name="Cube", operation="inset"))).operation == "inset"
    assert (
        await cap.bevel(TopologyEditRequestVO(object_name="Cube", operation="bevel", segments=4))
    ).operation == "bevel"
    assert (
        await cap.bridge_loops(TopologyEditRequestVO(object_name="Cube", operation="bridge_loops"))
    ).operation == "bridge_loops"


async def test_fr_003_rejects_operation_mismatch() -> None:
    ex = FakeBlenderExecutor()
    cap = ModelingTopologyExecutor(ex)
    with pytest.raises(ValueError, match="Expected operation"):
        await cap.extrude(TopologyEditRequestVO(object_name="Cube", operation="inset"))
    ex.assert_not_called()


async def test_fr_003_rejects_cuts_over_64() -> None:
    ex = FakeBlenderExecutor()
    cap = ModelingTopologyExecutor(ex)
    with pytest.raises(ValueError, match="cuts"):
        await cap.subdivide(TopologyEditRequestVO(object_name="Cube", operation="subdivide", cuts=128))
    ex.assert_not_called()


async def test_fr_003_rejects_negative_offset() -> None:
    ex = FakeBlenderExecutor()
    cap = ModelingTopologyExecutor(ex)
    with pytest.raises(ValueError, match="offset"):
        await cap.bevel(TopologyEditRequestVO(object_name="Cube", operation="bevel", offset=-0.5))
    ex.assert_not_called()


# ─── FR-Modeling-004: Mesh Cleanup ───────────────────────────────────────────


async def test_fr_004_merge_by_distance_returns_removed_count() -> None:
    ex = FakeBlenderExecutor(
        [
            {
                "object_name": "Cube",
                "operation": "merge_by_distance",
                "changed": True,
                "removed_vertices": 4,
                "removed_faces": 0,
                "converted_faces": 0,
            }
        ]
    )
    cap = ModelingCleanupExecutor(ex)
    res = await cap.merge_by_distance(
        MeshCleanupRequestVO(object_name="Cube", operation="merge_by_distance", merge_distance=0.001)
    )
    assert res.changed is True
    assert res.removed_vertices == 4


async def test_fr_004_other_cleanup_methods() -> None:
    ex = FakeBlenderExecutor(
        [
            {"object_name": "Cube", "operation": "dissolve_degenerate", "changed": True, "removed_faces": 1},
            {"object_name": "Cube", "operation": "fill_holes", "changed": True},
            {"object_name": "Cube", "operation": "convert_tris_quads", "changed": True, "converted_faces": 6},
        ]
    )
    cap = ModelingCleanupExecutor(ex)
    assert (await cap.dissolve_degenerate(MeshCleanupRequestVO(object_name="Cube", operation=""))).removed_faces == 1
    assert (
        await cap.fill_holes(MeshCleanupRequestVO(object_name="Cube", operation="fill_holes", sides=4))
    ).changed is True
    assert (
        await cap.convert_tris_quads(MeshCleanupRequestVO(object_name="Cube", operation="convert_tris_quads"))
    ).converted_faces == 6


async def test_fr_004_rejects_operation_mismatch() -> None:
    ex = FakeBlenderExecutor()
    cap = ModelingCleanupExecutor(ex)
    with pytest.raises(ValueError, match="Expected operation"):
        await cap.fill_holes(MeshCleanupRequestVO(object_name="Cube", operation="merge_by_distance"))
    ex.assert_not_called()


async def test_fr_004_rejects_negative_merge_distance() -> None:
    ex = FakeBlenderExecutor()
    cap = ModelingCleanupExecutor(ex)
    with pytest.raises(ValueError, match="merge_distance"):
        await cap.merge_by_distance(
            MeshCleanupRequestVO(object_name="Cube", operation="merge_by_distance", merge_distance=-1.0)
        )
    ex.assert_not_called()


@pytest.mark.parametrize("merge_distance", [MIN_MERGE_DISTANCE, MAX_MERGE_DISTANCE])
async def test_fr_004_accepts_merge_distance_boundaries(merge_distance: float) -> None:
    ex = FakeBlenderExecutor(
        [{"object_name": "Cube", "operation": "merge_by_distance", "changed": True, "removed_vertices": 2}]
    )
    cap = ModelingCleanupExecutor(ex)
    res = await cap.merge_by_distance(
        MeshCleanupRequestVO(object_name="Cube", operation="merge_by_distance", merge_distance=merge_distance)
    )
    assert res.changed is True
    assert res.removed_vertices == 2
    ex.assert_code(f"merge_distance = {merge_distance}")


# ─── FR-Modeling-005: Normals ────────────────────────────────────────────────


async def test_fr_005_set_shading_and_normals_ops() -> None:
    ex = FakeBlenderExecutor(
        [
            {"object_name": "Sphere", "operation": "set_shading", "changed": True},
            {"object_name": "Sphere", "operation": "recalculate_normals", "changed": True},
            {"object_name": "Sphere", "operation": "flip_normals", "changed": True},
        ]
    )
    cap = ModelingNormalsExecutor(ex)
    res = await cap.set_shading(
        MeshNormalsRequestVO(object_name="Sphere", operation="set_shading", smooth=True, angle_degrees=45.0)
    )
    assert res.changed is True
    assert res.vertex_count is None
    ex.assert_code("bpy.ops.object.shade_auto_smooth(angle=math.radians(angle_degrees))")
    assert "auto_smooth_angle" not in ex.calls[0]
    assert (await cap.recalculate_normals(MeshNormalsRequestVO(object_name="Sphere", operation=""))).changed is True
    assert (
        await cap.flip_normals(MeshNormalsRequestVO(object_name="Sphere", operation="flip_normals"))
    ).changed is True


@pytest.mark.parametrize("angle_degrees", [MIN_AUTO_SMOOTH_ANGLE, MAX_AUTO_SMOOTH_ANGLE])
async def test_fr_005_accepts_angle_boundaries(angle_degrees: float) -> None:
    ex = FakeBlenderExecutor([{"object_name": "Sphere", "operation": "set_shading", "changed": True}])
    cap = ModelingNormalsExecutor(ex)
    res = await cap.set_shading(
        MeshNormalsRequestVO(object_name="Sphere", operation="set_shading", smooth=True, angle_degrees=angle_degrees)
    )
    assert res.changed is True
    ex.assert_code(f"angle_degrees = {angle_degrees!r}")
    ex.assert_code("bpy.ops.object.shade_auto_smooth(angle=math.radians(angle_degrees))")


async def test_fr_005_rejects_operation_mismatch() -> None:
    ex = FakeBlenderExecutor()
    cap = ModelingNormalsExecutor(ex)
    with pytest.raises(ValueError, match="Expected operation"):
        await cap.flip_normals(MeshNormalsRequestVO(object_name="Sphere", operation="set_shading"))
    ex.assert_not_called()


@pytest.mark.parametrize("bad_angle", [-1.0, 200.0, math.inf])
async def test_fr_005_rejects_invalid_auto_smooth_angle(bad_angle: float) -> None:
    ex = FakeBlenderExecutor()
    cap = ModelingNormalsExecutor(ex)
    with pytest.raises(ValueError, match="angle_degrees"):
        await cap.set_shading(
            MeshNormalsRequestVO(object_name="Sphere", operation="set_shading", angle_degrees=bad_angle)
        )
    ex.assert_not_called()


# ─── Utility: Code Builders & parse_gateway_result ───────────────────────────


def test_code_builders_emit_valid_python_with_expected_parameters() -> None:
    insp = build_mesh_inspection_code("Cube", limit=25, validate=True)
    compile(insp, "<insp>", "exec")
    assert 'obj_name = "Cube"\nlimit = 25\nrun_validate = True\n' in insp
    assert "print(json.dumps(result))" in insp

    prim = build_primitive_creation_code("EMPTY", "MyEmpty", (1.0, 2.0, 3.0), size=4.0, segments=16)
    compile(prim, "<prim>", "exec")
    assert "loc = (1.0, 2.0, 3.0)\nsize = 4.0\nsegments = 16\n" in prim
    assert "print(json.dumps(result))" in prim

    topo = build_topology_edit_code("Cube", "bevel", (0, 2), offset=0.25, cuts=2, segments=3)
    compile(topo, "<topo>", "exec")
    assert "indices = (0, 2)\n" in topo
    assert "finally:\n    bpy.ops.object.mode_set(mode=prev_mode" in topo
    assert "print(json.dumps(result))" in topo

    clean = build_mesh_cleanup_code("Cube", "dissolve_degenerate", merge_distance=0.005, sides=4)
    compile(clean, "<clean>", "exec")
    assert "bpy.ops.mesh.dissolve_degenerate(threshold=merge_distance)" in clean
    assert "finally:\n    bpy.ops.object.mode_set(mode=prev_mode" in clean
    assert "print(json.dumps(result))" in clean

    norm = build_normals_code("Cube", "set_shading", inside=False, smooth=True, angle_degrees=None)
    compile(norm, "<norm>", "exec")
    assert "angle_degrees = None\n" in norm
    assert "null" not in norm
    assert "finally:\n        bpy.ops.object.mode_set(mode=prev_mode" in norm
    assert "print(json.dumps(result))" in norm


def test_parse_gateway_result_all_branches() -> None:
    with pytest.raises(ValueError, match="Object not found"):
        parse_gateway_result({"error": "Object not found: Ghost", "error_type": "ValueError"})

    with pytest.raises(ModelingError, match="Unexpected Blender failure") as exc_info:
        parse_gateway_result({"error": "Unexpected Blender failure"})
    assert exc_info.value.category == ModelingErrorCategory.GATEWAY_FAILURE

    with pytest.raises(ModelingError, match="non-mapping"):
        parse_gateway_result(SimpleNamespace(output=[1, 2, 3]))

    with pytest.raises(ModelingError, match="invalid JSON"):
        parse_gateway_result("{not-json")

    assert parse_gateway_result('{"ok": true}') == {"ok": True}

    # Real addon gateway shape: {"executed": True, "result": stdout}
    assert parse_gateway_result({"executed": True, "result": '{"vertex_count": 8}'}) == {"vertex_count": 8}

    # CodeExecutionAdapter shape: ExecutionResult(data=..., error=...)
    assert parse_gateway_result(SimpleNamespace(data='{"vertex_count": 8}', error=None)) == {"vertex_count": 8}
    with pytest.raises(ModelingError, match="Gateway execution error"):
        parse_gateway_result(SimpleNamespace(data=None, error="timeout"))

    with pytest.raises(ModelingError, match="non-mapping"):
        parse_gateway_result([1, 2, 3])


# ─── Utility: Direct Validator Tests ─────────────────────────────────────────


def test_validators_direct_edge_cases() -> None:
    assert validate_object_name("  Cube  ") == "Cube"
    with pytest.raises(ValueError, match="object_name must be a string"):
        validate_object_name(None)

    assert validate_inspection_limit(1) == 1
    assert validate_inspection_limit(1000) == 1000

    assert validate_finite_vector3((1, 2.5, -3)) == (1.0, 2.5, -3.0)
    with pytest.raises(ValueError, match="exactly 3"):
        validate_finite_vector3((1.0, 2.0))  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="numeric"):
        validate_finite_vector3((True, 0.0, 0.0))  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="finite"):
        validate_finite_vector3((0.0, math.nan, 0.0))
    with pytest.raises(ValueError, match="zero vector"):
        validate_finite_vector3((0.0, 0.0, 0.0), allow_zero=False)

    assert validate_primitive_request(PrimitiveCreationRequestVO(primitive_type="cube"))[0] == "CUBE"

    with pytest.raises(ValueError, match="non-negative integer"):
        validate_topology_request(
            TopologyEditRequestVO(object_name="Cube", operation="subdivide", selection_indices=(-1,))
        )
    with pytest.raises(ValueError, match="non-negative integer"):
        validate_topology_request(
            TopologyEditRequestVO(object_name="Cube", operation="subdivide", selection_indices=(True,))  # type: ignore[arg-type]
        )

    with pytest.raises(ValueError, match="merge_distance must be numeric"):
        validate_cleanup_request(
            MeshCleanupRequestVO(object_name="Cube", operation="merge_by_distance", merge_distance="0.001")  # type: ignore[arg-type]
        )
    with pytest.raises(ValueError, match="sides"):
        validate_cleanup_request(MeshCleanupRequestVO(object_name="Cube", operation="fill_holes", sides=-1))

    with pytest.raises(ValueError, match="angle_degrees must be numeric"):
        validate_normals_request(
            MeshNormalsRequestVO(object_name="Cube", operation="set_shading", angle_degrees=True)  # type: ignore[arg-type]
        )


@pytest.mark.parametrize("bad_limit", [True, False, 50.0, "50", None])
def test_validate_inspection_limit_rejects_bad_types(bad_limit: Any) -> None:
    with pytest.raises(ValueError, match="limit must be an integer"):
        validate_inspection_limit(bad_limit)


@pytest.mark.parametrize("bad_limit", [0, 1001])
def test_validate_inspection_limit_rejects_out_of_range(bad_limit: int) -> None:
    with pytest.raises(ValueError, match="limit must be between 1 and 1000"):
        validate_inspection_limit(bad_limit)


@pytest.mark.parametrize("bad_idx", [1.5, "1", None])
def test_validate_topology_rejects_non_int_selection_indices(bad_idx: Any) -> None:
    with pytest.raises(ValueError, match="selection index must be a non-negative integer"):
        validate_topology_request(
            TopologyEditRequestVO(object_name="Cube", operation="subdivide", selection_indices=(bad_idx,))
        )
