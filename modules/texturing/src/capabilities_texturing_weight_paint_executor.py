"""Capability: Texturing weight paint executor.

FR-Texturing-004: Weight paint operations.
Validates mesh object, vertex group name, weight bounds (0.0..1.0), and
bone weight assignment modes before delegating to the gateway.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from typing import Any

from modules.texturing.src.contract_texturing_protocol import ITexturingWeightPaintProtocol
from modules.texturing.src.taxonomy_texturing_constant import (
    MAX_WEIGHT,
    MAX_WEIGHT_GRADIENT_POINTS,
    MIN_WEIGHT,
    VALID_WEIGHT_MODES,
)
from modules.texturing.src.taxonomy_texturing_vo import (
    TexturingMutationVO,
    WeightPaintRequestVO,
)
from modules.texturing.src.utility_texturing_helper import (
    bounded_float,
    bounded_name,
    parse_mutation,
)


class TexturingWeightPaintExecutor(ITexturingWeightPaintProtocol):
    """Weight paint capability with explicit group, weight, and mode bounds."""

    # ─── Block 1: Module Declaration ───
    def __init__(self, code_executor: Any) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def set_weight(self, request: WeightPaintRequestVO) -> TexturingMutationVO:
        object_name = bounded_name(request.object_name, "object_name")
        vertex_group = bounded_name(request.vertex_group, "vertex_group")
        weight = bounded_float(request.weight, MIN_WEIGHT, MAX_WEIGHT, "weight")
        code = """
import bpy
obj = bpy.data.objects.get(__OBJECT_NAME__)
if obj is None or obj.type != "MESH":
    raise ValueError("Target object is not a MESH")
group = obj.vertex_groups.get(__GROUP_NAME__)
if group is None:
    raise ValueError("Target vertex group not found")
obj.vertex_groups.active_index = group.index
bpy.context.scene.tool_settings.unified_paint_settings.weight = __WEIGHT__
bpy.context.view_layer.objects.active = obj
bpy.ops.paint.weight_paint_toggle()
bpy.ops.paint.weight_set()
bpy.ops.paint.weight_paint_toggle()
result = {"changed": True, "target_name": obj.name, "reference": group.name, "message": "Vertex weight set"}
"""
        for token, value in {
            "__OBJECT_NAME__": object_name,
            "__GROUP_NAME__": vertex_group,
            "__WEIGHT__": weight,
        }.items():
            code = code.replace(token, json.dumps(value))
        result = await self._execute(code)
        return parse_mutation(result, object_name, vertex_group)

    async def apply_weight_gradient(self, request: WeightPaintRequestVO) -> TexturingMutationVO:
        object_name = bounded_name(request.object_name, "object_name")
        vertex_group = bounded_name(request.vertex_group, "vertex_group")
        weight = bounded_float(request.weight, MIN_WEIGHT, MAX_WEIGHT, "weight")
        # A weight gradient has at most two endpoints (start, end); cap accordingly.
        if len(request.gradient_points) > MAX_WEIGHT_GRADIENT_POINTS:
            raise ValueError(f"gradient_points must be <= {MAX_WEIGHT_GRADIENT_POINTS}")
        points = [[float(p[0]), float(p[1])] for p in request.gradient_points]
        code = """
import bpy
obj = bpy.data.objects.get(__OBJECT_NAME__)
if obj is None or obj.type != "MESH":
    raise ValueError("Target object is not a MESH")
group = obj.vertex_groups.get(__GROUP_NAME__)
if group is None:
    raise ValueError("Target vertex group not found")
obj.vertex_groups.active_index = group.index
bpy.context.scene.tool_settings.unified_paint_settings.weight = __WEIGHT__
pts = __POINTS__
xstart = int(pts[0][0]) if len(pts) >= 1 else 0
ystart = int(pts[0][1]) if len(pts) >= 1 else 0
xend = int(pts[1][0]) if len(pts) >= 2 else 100
yend = int(pts[1][1]) if len(pts) >= 2 else 0
bpy.context.view_layer.objects.active = obj
bpy.ops.paint.weight_paint_toggle()
bpy.ops.paint.weight_gradient(type="LINEAR", xstart=xstart, xend=xend, ystart=ystart, yend=yend)
bpy.ops.paint.weight_paint_toggle()
result = {"changed": True, "target_name": obj.name, "reference": group.name, "message": "Weight gradient applied"}
"""
        for token, value in {
            "__OBJECT_NAME__": object_name,
            "__GROUP_NAME__": vertex_group,
            "__WEIGHT__": weight,
            "__POINTS__": points,
        }.items():
            code = code.replace(token, json.dumps(value))
        result = await self._execute(code)
        return parse_mutation(result, object_name, vertex_group)

    async def assign_weights_from_bones(self, request: WeightPaintRequestVO) -> TexturingMutationVO:
        object_name = bounded_name(request.object_name, "object_name")
        vertex_group = bounded_name(request.vertex_group, "vertex_group")
        mode = str(request.mode).upper()
        if mode not in VALID_WEIGHT_MODES:
            raise ValueError(f"Unsupported weight assignment mode: {request.mode}")
        code = """
import bpy
obj = bpy.data.objects.get(__OBJECT_NAME__)
if obj is None or obj.type != "MESH":
    raise ValueError("Target object is not a MESH")
bpy.context.view_layer.objects.active = obj
bpy.ops.paint.weight_paint_toggle()
bpy.ops.paint.weight_from_bones(type=__MODE__)
bpy.ops.paint.weight_paint_toggle()
result = {"changed": True, "target_name": obj.name, "reference": __GROUP_NAME__, "message": "Weights assigned from bones"}
"""
        for token, value in {
            "__OBJECT_NAME__": object_name,
            "__GROUP_NAME__": vertex_group,
            "__MODE__": mode,
        }.items():
            code = code.replace(token, json.dumps(value))
        result = await self._execute(code)
        return parse_mutation(result, object_name, vertex_group)

    # ─── Block 3: Module Helpers ───
    async def _execute(self, code: str) -> Mapping[str, object]:
        result = await self._code_executor.execute_blender_code(code)
        if isinstance(result, Mapping):
            return result
        raise RuntimeError("Gateway returned a non-object weight paint result")
