"""Unit tests for modules/sculpting (FR-Sculpting-001..006)."""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, field

import pytest

from modules.sculpting.src.root_sculpting_container import create_sculpting_feature
from modules.sculpting.src.taxonomy_sculpting_vo import (
    DyntopoRequestVO,
    FaceSetRequestVO,
    SculptMaskRequestVO,
    SculptModeRequestVO,
    SculptRemeshRequestVO,
    SculptStrokePointVO,
    SculptStrokeRequestVO,
)


@dataclass
class _MockGateway:
    calls: list[str] = field(default_factory=list)
    response: object = field(default_factory=lambda: {"changed": True})
    error: Exception | None = None

    async def execute_blender_code(self, code: str) -> object:
        self.calls.append(code)
        if self.error is not None:
            raise self.error
        return self.response


@dataclass
class _LegacyPythonGateway:
    calls: list[str] = field(default_factory=list)
    response: str = field(default_factory=lambda: json.dumps({"changed": True, "dyntopo_enabled": True}))

    async def execute_python(self, code: str) -> str:
        self.calls.append(code)
        return self.response


@dataclass
class _MockEventEmitter:
    events: list[object] = field(default_factory=list)

    async def emit(self, event: object) -> None:
        self.events.append(event)


@pytest.mark.asyncio
async def test_fr_001_mode_symmetry_and_pivot() -> None:
    gateway = _MockGateway(
        response={
            "object_name": "SculptMesh",
            "operation": "set_sculpt_mode",
            "changed": True,
            "sculpt_mode_active": True,
            "symmetry_axes": [True, False, True],
            "event_name": "sculpting.mode.updated",
        }
    )
    emitter = _MockEventEmitter()
    feature = create_sculpting_feature(gateway, event_emitter=emitter)

    res1 = await feature.set_sculpt_mode(
        SculptModeRequestVO(object_name="SculptMesh", enabled=True, symmetry_x=True, symmetry_z=True)
    )
    assert res1.sculpt_mode_active is True
    assert res1.symmetry_axes == (True, False, True)
    assert len(emitter.events) == 1

    res2 = await feature.symmetrize_sculpt(
        SculptModeRequestVO(object_name="SculptMesh", direction="NEGATIVE_X")
    )
    assert res2.changed is True
    assert "sculpt.symmetrize" in gateway.calls[-1]

    res3 = await feature.set_pivot_position(
        SculptModeRequestVO(object_name="SculptMesh", pivot_mode="UNMASKED")
    )
    assert res3.changed is True
    assert "set_pivot_position" in gateway.calls[-1]


@pytest.mark.asyncio
async def test_fr_002_brush_and_filters() -> None:
    gateway = _MockGateway(response={"object_name": "Head", "changed": True, "vertex_count": 100})
    feature = create_sculpting_feature(gateway)

    res1 = await feature.apply_brush_stroke(
        SculptStrokeRequestVO(
            object_name="Head",
            brush_type="CLAY_STRIPS",
            radius=25.0,
            strength=0.6,
            stroke_points=(
                SculptStrokePointVO(location=(0.0, 0.0, 0.0), pressure=0.8),
                SculptStrokePointVO(location=(0.1, 0.2, 0.3), pressure=1.0),
            ),
        )
    )
    assert res1.changed is True
    assert "brush_stroke" in gateway.calls[-1]

    res2 = await feature.apply_mesh_filter(
        SculptStrokeRequestVO(object_name="Head", filter_type="SMOOTH", strength=0.4)
    )
    assert res2.operation == "apply_mesh_filter"
    assert "mesh_filter" in gateway.calls[-1]

    res3 = await feature.apply_cloth_filter(
        SculptStrokeRequestVO(object_name="Head", filter_type="GRAVITY", strength=-0.2)
    )
    assert res3.operation == "apply_cloth_filter"
    assert "cloth_filter" in gateway.calls[-1]


@pytest.mark.asyncio
async def test_fr_003_dyntopo_with_execute_python_fallback() -> None:
    gateway = _LegacyPythonGateway()
    feature = create_sculpting_feature(gateway)

    res1 = await feature.configure_dyntopo(
        DyntopoRequestVO(
            object_name="Body",
            enabled=True,
            detail_size=8.0,
            refine_method="SUBDIVIDE_COLLAPSE",
            type_method="CONSTANT",
        )
    )
    assert res1.dyntopo_enabled is True
    assert "dynamic_topology_toggle" in gateway.calls[-1]

    res2 = await feature.flood_fill_dyntopo(DyntopoRequestVO(object_name="Body", detail_size=6.0))
    assert res2.changed is True
    assert "detail_flood_fill" in gateway.calls[-1]


@pytest.mark.asyncio
async def test_fr_004_multires_and_remesh() -> None:
    gateway = _MockGateway(
        response={"object_name": "Torso", "changed": True, "vertex_count": 2048, "face_count": 2046}
    )
    feature = create_sculpting_feature(gateway)

    res1 = await feature.configure_multires(
        SculptRemeshRequestVO(object_name="Torso", levels=2, sculpt_levels=3, render_levels=4)
    )
    assert res1.vertex_count == 2048
    assert "MULTIRES" in gateway.calls[-1]

    res2 = await feature.subdivide_multires(SculptRemeshRequestVO(object_name="Torso", levels=2))
    assert res2.operation == "subdivide_multires"
    assert "multires_subdivide" in gateway.calls[-1]

    res3 = await feature.voxel_remesh(SculptRemeshRequestVO(object_name="Torso", voxel_size=0.05))
    assert res3.operation == "voxel_remesh"
    assert "voxel_remesh" in gateway.calls[-1]

    res4 = await feature.quad_remesh(SculptRemeshRequestVO(object_name="Torso", target_faces=5000))
    assert res4.operation == "quad_remesh"
    assert "quadriflow_remesh" in gateway.calls[-1]


@pytest.mark.asyncio
async def test_fr_005_mask_operations() -> None:
    gateway = _MockGateway(
        response={"object_name": "Arm", "changed": True, "extracted_object_name": "Arm_Extracted"}
    )
    feature = create_sculpting_feature(gateway)

    await feature.init_mask(SculptMaskRequestVO(object_name="Arm", init_mode="RANDOM_PER_VERTEX"))
    assert "mask_init" in gateway.calls[-1]

    await feature.filter_mask(SculptMaskRequestVO(object_name="Arm", filter_type="GROW", iterations=3))
    assert "mask_filter" in gateway.calls[-1]

    await feature.mask_from_cavity(SculptMaskRequestVO(object_name="Arm", threshold=0.25))
    assert "mask_from_cavity" in gateway.calls[-1]

    res4 = await feature.extract_masked_mesh(SculptMaskRequestVO(object_name="Arm"))
    assert res4.extracted_object_name == "Arm_Extracted"
    assert "mask_extract" in gateway.calls[-1]


@pytest.mark.asyncio
async def test_fr_006_face_set_operations() -> None:
    gateway = _MockGateway(
        response={"object_name": "Leg", "changed": True, "extracted_object_name": "Leg_Part"}
    )
    feature = create_sculpting_feature(gateway)

    await feature.init_face_sets(FaceSetRequestVO(object_name="Leg", init_mode="LOOSE_PARTS"))
    assert "face_sets_init" in gateway.calls[-1]

    await feature.create_face_set(FaceSetRequestVO(object_name="Leg"))
    assert "face_sets_create" in gateway.calls[-1]

    await feature.edit_face_set(FaceSetRequestVO(object_name="Leg", edit_mode="GROW", strength=0.75))
    assert "face_set_edit" in gateway.calls[-1]

    res4 = await feature.extract_face_set(FaceSetRequestVO(object_name="Leg"))
    assert res4.extracted_object_name == "Leg_Part"
    assert "face_set_extract" in gateway.calls[-1]


@pytest.mark.asyncio
async def test_validation_and_gateway_errors() -> None:
    gateway = _MockGateway()
    feature = create_sculpting_feature(gateway)

    with pytest.raises(ValueError, match="object_name"):
        await feature.set_sculpt_mode(SculptModeRequestVO(object_name="   "))

    with pytest.raises(ValueError, match="Invalid symmetry direction"):
        await feature.symmetrize_sculpt(SculptModeRequestVO(object_name="Cube", direction="BAD"))

    with pytest.raises(ValueError, match="Invalid pivot mode"):
        await feature.set_pivot_position(SculptModeRequestVO(object_name="Cube", pivot_mode="BAD"))

    with pytest.raises(ValueError, match="Unsupported brush type"):
        await feature.apply_brush_stroke(
            SculptStrokeRequestVO(
                object_name="Cube",
                brush_type="INVALID",
                stroke_points=(SculptStrokePointVO((0.0, 0.0, 0.0)),),
            )
        )

    with pytest.raises(ValueError, match="radius"):
        await feature.apply_brush_stroke(
            SculptStrokeRequestVO(
                object_name="Cube",
                radius=math.nan,
                stroke_points=(SculptStrokePointVO((0.0, 0.0, 0.0)),),
            )
        )

    with pytest.raises(ValueError, match="stroke_points"):
        await feature.apply_brush_stroke(SculptStrokeRequestVO(object_name="Cube", stroke_points=()))

    with pytest.raises(ValueError, match="detail_size"):
        await feature.configure_dyntopo(DyntopoRequestVO(object_name="Cube", detail_size=0.0))

    with pytest.raises(ValueError, match="levels"):
        await feature.configure_multires(SculptRemeshRequestVO(object_name="Cube", levels=99))

    with pytest.raises(ValueError, match="voxel_size"):
        await feature.voxel_remesh(SculptRemeshRequestVO(object_name="Cube", voxel_size=0.0))

    with pytest.raises(ValueError, match="target_faces"):
        await feature.quad_remesh(SculptRemeshRequestVO(object_name="Cube", target_faces=1))

    with pytest.raises(ValueError, match="iterations"):
        await feature.filter_mask(SculptMaskRequestVO(object_name="Cube", iterations=1000))

    with pytest.raises(ValueError, match="Unsupported face set edit_mode"):
        await feature.edit_face_set(FaceSetRequestVO(object_name="Cube", edit_mode="BAD"))

    failing_gateway = _MockGateway(error=ConnectionError("bridge down"))
    failing_feature = create_sculpting_feature(failing_gateway)
    with pytest.raises(RuntimeError, match="gateway failure"):
        await failing_feature.set_sculpt_mode(SculptModeRequestVO(object_name="Cube"))
