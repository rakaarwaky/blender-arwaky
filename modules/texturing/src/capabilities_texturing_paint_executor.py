"""Capability: Texturing paint executor.

FR-Texturing-002: Texture paint operations.
Validates target mesh object, slot types, color bounds, and stroke point
limits before delegating to the gateway.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from typing import Any

from modules.texturing.src.contract_texturing_protocol import ITexturingPaintProtocol
from modules.texturing.src.taxonomy_texturing_constant import (
    MAX_BRUSH_STROKE_POINTS,
    VALID_PAINT_SLOT_TYPES,
)
from modules.texturing.src.taxonomy_texturing_vo import (
    TexturePaintRequestVO,
    TexturingMutationVO,
)
from modules.texturing.src.utility_texturing_helper import (
    bounded_dims,
    bounded_name,
    parse_mutation,
    validate_rgba,
)


class TexturingPaintExecutor(ITexturingPaintProtocol):
    """Texture paint capability with explicit slot, color, and stroke bounds."""

    # ─── Block 1: Module Declaration ───
    def __init__(self, code_executor: Any) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def add_paint_slot(self, request: TexturePaintRequestVO) -> TexturingMutationVO:
        object_name = bounded_name(request.object_name, "object_name")
        slot_type = str(request.slot_type).upper()
        if slot_type not in VALID_PAINT_SLOT_TYPES:
            raise ValueError(f"Unsupported paint slot type: {request.slot_type}")
        width, height = bounded_dims(request.width, request.height)
        code = """
import bpy
obj = bpy.data.objects.get(__OBJECT_NAME__)
if obj is None or obj.type != "MESH":
    raise ValueError("Target object is not a MESH")
mat = obj.active_material
if mat is None:
    mat = obj.material_slots[0].material if obj.material_slots else None
    if mat is None:
        mat = bpy.data.materials.new(__OBJECT_NAME__ + "_TexPaint")
        obj.data.materials.append(mat)
mat.use_nodes = True
node_tree = mat.node_tree
nodes = node_tree.nodes
links = node_tree.links
existing = nodes.get(__SLOT_TYPE__)
if existing:
    node = existing
else:
    node = nodes.new("ShaderNodeTexImage")
    node.name = __SLOT_TYPE__
    image = bpy.data.images.new(__SLOT_TYPE__, __WIDTH__, __HEIGHT__, alpha=True)
    node.image = image
    for socket in nodes:
        if socket.name == "Principled BSDF":
            links.new(node.outputs["Color"], socket.inputs["Base Color"])
            break
result = {"changed": True, "target_name": obj.name, "reference": node.name, "message": "Paint slot added"}
"""
        for token, value in {
            "__OBJECT_NAME__": object_name,
            "__SLOT_TYPE__": slot_type,
            "__WIDTH__": width,
            "__HEIGHT__": height,
        }.items():
            code = code.replace(token, json.dumps(value))
        result = await self._execute(code)
        return parse_mutation(result, object_name, slot_type)

    async def apply_texture_paint(self, request: TexturePaintRequestVO) -> TexturingMutationVO:
        object_name = bounded_name(request.object_name, "object_name")
        validate_rgba(request.color)
        if len(request.stroke_points) > MAX_BRUSH_STROKE_POINTS:
            raise ValueError(f"stroke_points must be <= {MAX_BRUSH_STROKE_POINTS}")
        stroke_points = [[float(p[0]), float(p[1]), float(p[2])] for p in request.stroke_points]
        code = """
import bpy
obj = bpy.data.objects.get(__OBJECT_NAME__)
if obj is None or obj.type != "MESH":
    raise ValueError("Target object is not a MESH")
if __STROKE_POINTS__:
    bpy.context.view_layer.objects.active = obj
    bpy.ops.paint.texture_paint_toggle()
    strokes = [{"name": "stroke", "location": pt, "mouse": (0.0, 0.0), "pressure": 1.0, "size": 10.0, "pen_flip": False, "time": 0.0, "is_start": i == 0} for i, pt in enumerate(__STROKE_POINTS__)]
    bpy.ops.paint.image_paint(stroke=strokes)
    bpy.ops.paint.texture_paint_toggle()
result = {"changed": True, "target_name": obj.name, "message": "Texture paint applied"}
"""
        code = code.replace("__OBJECT_NAME__", json.dumps(object_name))
        code = code.replace("__STROKE_POINTS__", json.dumps(stroke_points))
        result = await self._execute(code)
        return parse_mutation(result, object_name)

    async def project_image_paint(self, request: TexturePaintRequestVO) -> TexturingMutationVO:
        object_name = bounded_name(request.object_name, "object_name")
        slot_type = str(request.slot_type).upper()
        if slot_type not in VALID_PAINT_SLOT_TYPES:
            raise ValueError(f"Unsupported paint slot type: {request.slot_type}")
        image_name = request.image_name or slot_type
        code = """
import bpy
obj = bpy.data.objects.get(__OBJECT_NAME__)
if obj is None or obj.type != "MESH":
    raise ValueError("Target object is not a MESH")
image = bpy.data.images.get(__IMAGE_NAME__)
if image is None:
    raise ValueError("Target image not found")
bpy.context.view_layer.objects.active = obj
bpy.ops.paint.project_image(image=image.name)
result = {"changed": True, "target_name": obj.name, "reference": image.name, "message": "Image paint projected"}
"""
        code = code.replace("__OBJECT_NAME__", json.dumps(object_name))
        code = code.replace("__IMAGE_NAME__", json.dumps(image_name))
        result = await self._execute(code)
        return parse_mutation(result, object_name, image_name)

    # ─── Block 3: Module Helpers ───
    async def _execute(self, code: str) -> Mapping[str, object]:
        result = await self._code_executor.execute_blender_code(code)
        if isinstance(result, Mapping):
            return result
        raise RuntimeError("Gateway returned a non-object texturing paint result")
