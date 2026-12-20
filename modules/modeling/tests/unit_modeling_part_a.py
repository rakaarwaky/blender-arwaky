"""Unit tests for modules/modeling Part A (FR-Modeling-001..005)."""

from __future__ import annotations

import json
import math
from types import SimpleNamespace

import pytest

from modules.modeling.src.capabilities_modeling_cleanup_executor import ModelingCleanupExecutor
from modules.modeling.src.capabilities_modeling_inspection_executor import ModelingInspectionExecutor
from modules.modeling.src.capabilities_modeling_normals_executor import ModelingNormalsExecutor
from modules.modeling.src.capabilities_modeling_primitive_executor import ModelingPrimitiveExecutor
from modules.modeling.src.capabilities_modeling_topology_executor import ModelingTopologyExecutor
from modules.modeling.src.taxonomy_modeling_vo import (
    MeshCleanupRequestVO,
    MeshInspectionRequestVO,
    MeshNormalsRequestVO,
    PrimitiveCreationRequestVO,
    TopologyEditRequestVO,
)
from modules.modeling.src.utility_modeling_code_builder import parse_gateway_result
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
    cap = ModelingInspectionExecutor(FakeBlenderExecutor())
    with pytest.raises(ValueError, match="limit"):
        await cap.get_statistics(MeshInspectionRequestVO(object_name="Cube", limit=bad_limit))


async def test_fr_001_non_mesh_or_missing_raises_value_error() -> None:
    ex = FakeBlenderExecutor([ValueError("Object is not a MESH: Cam")])
    cap = ModelingInspectionExecutor(ex)
    with pytest.raises(ValueError, match="not a MESH"):
        await cap.get_statistics(MeshInspectionRequestVO(object_name="Cam"))


async def test_fr_001_gateway_failure_raises_runtime_error() -> None:
    ex = FakeBlenderExecutor([ConnectionError("socket closed")])
    cap = ModelingInspectionExecutor(ex)
    with pytest.raises(RuntimeError, match="Gateway execution failed"):
        await cap.get_statistics(MeshInspectionRequestVO(object_name="Cube"))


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
    assert "primitive_cube_add" in ex.calls[0]


async def test_fr_002_rejects_unsupported_primitive_type() -> None:
    cap = ModelingPrimitiveExecutor(FakeBlenderExecutor())
    with pytest.raises(ValueError, match="Unsupported primitive_type"):
        await cap.create_primitive(PrimitiveCreationRequestVO(primitive_type="PYRAMID"))


@pytest.mark.parametrize("segments", [1, 2, 513])
async def test_fr_002_rejects_invalid_segments(segments: int) -> None:
    cap = ModelingPrimitiveExecutor(FakeBlenderExecutor())
    with pytest.raises(ValueError, match="segments"):
        await cap.create_primitive(PrimitiveCreationRequestVO(primitive_type="SPHERE", segments=segments))


@pytest.mark.parametrize("size", [0.0, -1.0, 20000.0, math.nan])
async def test_fr_002_rejects_invalid_size(size: float) -> None:
    cap = ModelingPrimitiveExecutor(FakeBlenderExecutor())
    with pytest.raises(ValueError, match="size"):
        await cap.create_primitive(PrimitiveCreationRequestVO(primitive_type="CUBE", size=size))


# ─── FR-Modeling-003: Topology ───────────────────────────────────────────────


async def test_fr_003_subdivide_increases_face_count() -> None:
    ex = FakeBlenderExecutor(
        [{"object_name": "Cube", "operation": "subdivide", "changed": True, "vertex_count": 26, "face_count": 24}]
    )
    cap = ModelingTopologyExecutor(ex)
    res = await cap.subdivide(TopologyEditRequestVO(object_name="Cube", operation="subdivide", cuts=2))
    assert res.changed is True
    assert res.face_count == 24
    assert "cuts = 2" in ex.calls[0]
    assert "bpy.ops.mesh.subdivide(number_cuts=cuts)" in ex.calls[0]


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


async def test_fr_003_rejects_cuts_over_64() -> None:
    cap = ModelingTopologyExecutor(FakeBlenderExecutor())
    with pytest.raises(ValueError, match="cuts"):
        await cap.subdivide(TopologyEditRequestVO(object_name="Cube", operation="subdivide", cuts=128))


async def test_fr_003_rejects_negative_offset() -> None:
    cap = ModelingTopologyExecutor(FakeBlenderExecutor())
    with pytest.raises(ValueError, match="offset"):
        await cap.bevel(TopologyEditRequestVO(object_name="Cube", operation="bevel", offset=-0.5))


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


async def test_fr_004_rejects_negative_merge_distance() -> None:
    cap = ModelingCleanupExecutor(FakeBlenderExecutor())
    with pytest.raises(ValueError, match="merge_distance"):
        await cap.merge_by_distance(
            MeshCleanupRequestVO(object_name="Cube", operation="merge_by_distance", merge_distance=-1.0)
        )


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
    assert (await cap.recalculate_normals(MeshNormalsRequestVO(object_name="Sphere", operation=""))).changed is True
    assert (
        await cap.flip_normals(MeshNormalsRequestVO(object_name="Sphere", operation="flip_normals"))
    ).changed is True


@pytest.mark.parametrize("bad_angle", [-1.0, 200.0, math.inf])
async def test_fr_005_rejects_invalid_auto_smooth_angle(bad_angle: float) -> None:
    cap = ModelingNormalsExecutor(FakeBlenderExecutor())
    with pytest.raises(ValueError, match="angle_degrees"):
        await cap.set_shading(
            MeshNormalsRequestVO(object_name="Sphere", operation="set_shading", angle_degrees=bad_angle)
        )


# ─── Utility: parse_gateway_result ───────────────────────────────────────────


def test_parse_gateway_result_raises_value_error_for_blender_value_error() -> None:
    with pytest.raises(ValueError, match="Object not found"):
        parse_gateway_result({"error": "Object not found: Ghost", "error_type": "ValueError"})


def test_parse_gateway_result_rejects_non_mapping() -> None:
    with pytest.raises(RuntimeError, match="non-mapping"):
        parse_gateway_result([1, 2, 3])
