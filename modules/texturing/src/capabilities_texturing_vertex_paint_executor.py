"""Capability: Texturing vertex paint executor.

FR-Texturing-003: Vertex paint operations.
Validates mesh object, color attribute layer name, blur strength, dirt angle,
and RGBA bounds before delegating to the gateway.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from typing import Any

from modules.texturing.src.contract_texturing_protocol import ITexturingVertexPaintProtocol
from modules.texturing.src.taxonomy_texturing_constant import (
    MAX_BLUR_STRENGTH,
    MAX_DIRT_ANGLE,
    MIN_BLUR_STRENGTH,
    MIN_DIRT_ANGLE,
    VALID_VERTEX_ADJUST_OPS,
)
from modules.texturing.src.taxonomy_texturing_vo import (
    TexturingMutationVO,
    VertexPaintRequestVO,
)
from modules.texturing.src.utility_texturing_helper import (
    bounded_float,
    bounded_name,
    parse_mutation,
    validate_rgba,
)


class TexturingVertexPaintExecutor(ITexturingVertexPaintProtocol):
    """Vertex paint capability with explicit layer, dirt, and color bounds."""

    # ─── Block 1: Module Declaration ───
    def __init__(self, code_executor: Any) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def set_vertex_color(self, request: VertexPaintRequestVO) -> TexturingMutationVO:
        object_name = bounded_name(request.object_name, "object_name")
        layer_name = bounded_name(request.layer_name, "layer_name")
        validate_rgba(request.color)
        code = """
import bpy
obj = bpy.data.objects.get(__OBJECT_NAME__)
if obj is None or obj.type != "MESH":
    raise ValueError("Target object is not a MESH")
color_attrs = obj.data.color_attributes
if __LAYER_NAME__ not in color_attrs:
    color_attrs.new(name=__LAYER_NAME__, type="BYTE_COLOR", domain="CORNER")
color_attrs.active_color = color_attrs[__LAYER_NAME__]
bpy.context.view_layer.objects.active = obj
bpy.ops.paint.vertex_paint_toggle()
bpy.ops.paint.vertex_color_set()
bpy.ops.paint.vertex_paint_toggle()
result = {"changed": True, "target_name": obj.name, "reference": __LAYER_NAME__, "message": "Vertex color set"}
"""
        for token, value in {
            "__OBJECT_NAME__": object_name,
            "__LAYER_NAME__": layer_name,
        }.items():
            code = code.replace(token, json.dumps(value))
        result = await self._execute(code)
        return parse_mutation(result, object_name, layer_name)

    async def smooth_vertex_color(self, request: VertexPaintRequestVO) -> TexturingMutationVO:
        object_name = bounded_name(request.object_name, "object_name")
        layer_name = bounded_name(request.layer_name, "layer_name")
        code = """
import bpy
obj = bpy.data.objects.get(__OBJECT_NAME__)
if obj is None or obj.type != "MESH":
    raise ValueError("Target object is not a MESH")
bpy.context.view_layer.objects.active = obj
bpy.ops.paint.vertex_paint_toggle()
bpy.ops.paint.vertex_color_smooth()
bpy.ops.paint.vertex_paint_toggle()
result = {"changed": True, "target_name": obj.name, "reference": __LAYER_NAME__, "message": "Vertex color smoothed"}
"""
        for token, value in {
            "__OBJECT_NAME__": object_name,
            "__LAYER_NAME__": layer_name,
        }.items():
            code = code.replace(token, json.dumps(value))
        result = await self._execute(code)
        return parse_mutation(result, object_name, layer_name)

    async def bake_vertex_dirt(self, request: VertexPaintRequestVO) -> TexturingMutationVO:
        object_name = bounded_name(request.object_name, "object_name")
        layer_name = bounded_name(request.layer_name, "layer_name")
        blur_strength = bounded_float(request.blur_strength, MIN_BLUR_STRENGTH, MAX_BLUR_STRENGTH, "blur_strength")
        # `dirt_angle` is a degree value (0.0..180.0) matching the dispatcher schema's
        # "Dirt angle in degrees (0.0..180.0)" description; convert to radians before
        # calling `bpy.ops.paint.vertex_color_dirt`.
        dirt_angle = bounded_float(request.dirt_angle, MIN_DIRT_ANGLE, MAX_DIRT_ANGLE, "dirt_angle")
        code = """
import bpy
import math
obj = bpy.data.objects.get(__OBJECT_NAME__)
if obj is None or obj.type != "MESH":
    raise ValueError("Target object is not a MESH")
bpy.context.view_layer.objects.active = obj
bpy.ops.paint.vertex_paint_toggle()
bpy.ops.paint.vertex_color_dirt(blur_strength=__BLUR_STRENGTH__, dirt_angle=math.radians(__DIRT_ANGLE__))
bpy.ops.paint.vertex_paint_toggle()
result = {"changed": True, "target_name": obj.name, "reference": __LAYER_NAME__, "message": "Vertex dirt baked"}
"""
        code = code.replace("__OBJECT_NAME__", json.dumps(object_name))
        code = code.replace("__LAYER_NAME__", json.dumps(layer_name))
        code = code.replace("__BLUR_STRENGTH__", json.dumps(blur_strength))
        code = code.replace("__DIRT_ANGLE__", json.dumps(dirt_angle))
        result = await self._execute(code)
        return parse_mutation(result, object_name, layer_name)

    async def adjust_vertex_color(self, request: VertexPaintRequestVO) -> TexturingMutationVO:
        object_name = bounded_name(request.object_name, "object_name")
        layer_name = bounded_name(request.layer_name, "layer_name")
        operation = str(request.operation).upper()
        if operation not in VALID_VERTEX_ADJUST_OPS:
            raise ValueError(f"Unsupported vertex color adjustment operation: {request.operation}")
        code = """
import bpy
obj = bpy.data.objects.get(__OBJECT_NAME__)
if obj is None or obj.type != "MESH":
    raise ValueError("Target object is not a MESH")
bpy.context.view_layer.objects.active = obj
bpy.ops.paint.vertex_paint_toggle()
if __OPERATION__ == "HSV":
    bpy.ops.paint.vertex_color_hsv(h=__HUE__, s=__SATURATION__, v=__VALUE__)
else:
    bpy.ops.paint.vertex_color_levels()
bpy.ops.paint.vertex_paint_toggle()
result = {"changed": True, "target_name": obj.name, "reference": __LAYER_NAME__, "message": "Vertex color adjusted"}
"""
        for token, value in {
            "__OBJECT_NAME__": object_name,
            "__LAYER_NAME__": layer_name,
            "__OPERATION__": operation,
            "__HUE__": float(request.hue),
            "__SATURATION__": float(request.saturation),
            "__VALUE__": float(request.value),
        }.items():
            code = code.replace(token, json.dumps(value))
        result = await self._execute(code)
        return parse_mutation(result, object_name, layer_name)

    # ─── Block 3: Module Helpers ───
    async def _execute(self, code: str) -> Mapping[str, object]:
        result = await self._code_executor.execute_blender_code(code)
        if isinstance(result, Mapping):
            return result
        raise RuntimeError("Gateway returned a non-object vertex paint result")
