"""Sculpting utility: FR-Sculpting-002 brush stroke and filter code builders."""

from __future__ import annotations

import json

from modules.shared.src.taxonomy_core_vo import PythonCode

from .taxonomy_sculpting_code_builder_support import (
    ensure_sculpt_mode_lines,
    mesh_preamble,
    result_tail_lines,
)
from .taxonomy_sculpting_vo import SculptStrokeRequestVO


def build_brush_stroke_code(request: SculptStrokeRequestVO) -> PythonCode:
    """Build Blender code for FR-Sculpting-002 apply_brush_stroke."""
    stroke_payload = [
        {
            "name": f"stroke_{idx}",
            "location": [float(pt.location[0]), float(pt.location[1]), float(pt.location[2])],
            "mouse": [0.0, 0.0],
            "mouse_event": [0.0, 0.0],
            "pressure": float(pt.pressure),
            "size": float(request.radius),
            "x_tilt": 0.0,
            "y_tilt": 0.0,
            "time": float(idx) * 0.01,
            "is_start": idx == 0,
        }
        for idx, pt in enumerate(request.stroke_points)
    ]
    lines = mesh_preamble(request.object_name)
    lines.extend(ensure_sculpt_mode_lines())
    lines.extend(
        [
            f"brush_type = {json.dumps(str(request.brush_type))}",
            f"radius = {float(request.radius)!r}",
            f"strength = {float(request.strength)!r}",
            f"stroke_data = {json.dumps(stroke_payload)}",
            "sculpt = bpy.context.scene.tool_settings.sculpt",
            "if sculpt.brush is not None:",
            "    sculpt.brush.size = int(round(radius))",
            "    sculpt.brush.strength = float(strength)",
            "bpy.ops.sculpt.brush_stroke(stroke=stroke_data)",
        ]
    )
    lines.extend(
        result_tail_lines(
            "apply_brush_stroke",
            f"Applied {request.brush_type} brush stroke",
            fields={"sculpt_mode_active": "obj.mode == 'SCULPT'"},
        )
    )
    return PythonCode("\n".join(lines))


def build_mesh_filter_code(request: SculptStrokeRequestVO) -> PythonCode:
    """Build Blender code for FR-Sculpting-002 apply_mesh_filter."""
    lines = mesh_preamble(request.object_name)
    lines.extend(ensure_sculpt_mode_lines())
    lines.extend(
        [
            f"filter_type = {json.dumps(str(request.filter_type))}",
            f"strength = {float(request.strength)!r}",
            "bpy.ops.sculpt.mesh_filter(type=filter_type, strength=strength)",
        ]
    )
    lines.extend(
        result_tail_lines(
            "apply_mesh_filter",
            f"Applied mesh filter {request.filter_type}",
            fields={"sculpt_mode_active": "obj.mode == 'SCULPT'"},
        )
    )
    return PythonCode("\n".join(lines))


def build_cloth_filter_code(request: SculptStrokeRequestVO) -> PythonCode:
    """Build Blender code for FR-Sculpting-002 apply_cloth_filter."""
    lines = mesh_preamble(request.object_name)
    lines.extend(ensure_sculpt_mode_lines())
    lines.extend(
        [
            f"filter_type = {json.dumps(str(request.filter_type))}",
            f"strength = {float(request.strength)!r}",
            "bpy.ops.sculpt.cloth_filter(type=filter_type, strength=strength)",
        ]
    )
    lines.extend(
        result_tail_lines(
            "apply_cloth_filter",
            f"Applied cloth filter {request.filter_type}",
            fields={"sculpt_mode_active": "obj.mode == 'SCULPT'"},
        )
    )
    return PythonCode("\n".join(lines))
