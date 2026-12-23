"""Sculpting utility: FR-Sculpting-003 Dynamic Topology code builders."""

from __future__ import annotations

import json

from modules.shared.src.taxonomy_core_vo import PythonCode

from .taxonomy_sculpting_code_builder_support import (
    ensure_sculpt_mode_lines,
    mesh_preamble,
    result_tail_lines,
)
from .taxonomy_sculpting_vo import DyntopoRequestVO


def build_configure_dyntopo_code(request: DyntopoRequestVO) -> PythonCode:
    """Build Blender code for FR-Sculpting-003 configure_dyntopo."""
    lines = mesh_preamble(request.object_name)
    lines.extend(ensure_sculpt_mode_lines())
    lines.extend(
        [
            f"enabled = {bool(request.enabled)!r}",
            f"detail_size = {float(request.detail_size)!r}",
            f"refine_method = {json.dumps(str(request.refine_method))}",
            f"type_method = {json.dumps(str(request.type_method))}",
            f"flood_fill = {bool(request.flood_fill)!r}",
            "is_active = bool(obj.use_dynamic_topology_sculpting)",
            "if enabled != is_active:",
            "    bpy.ops.sculpt.dynamic_topology_toggle()",
            "sculpt = bpy.context.scene.tool_settings.sculpt",
            "sculpt.detail_refine_method = refine_method",
            "sculpt.detail_type_method = type_method",
            "if type_method == 'CONSTANT':",
            "    sculpt.constant_detail_resolution = detail_size",
            "else:",
            "    sculpt.detail_size = detail_size",
            "if flood_fill and bool(obj.use_dynamic_topology_sculpting):",
            "    bpy.ops.sculpt.detail_flood_fill()",
        ]
    )
    lines.extend(
        result_tail_lines(
            "configure_dyntopo",
            "Dyntopo configured",
            fields={
                "sculpt_mode_active": "obj.mode == 'SCULPT'",
                "dyntopo_enabled": "bool(obj.use_dynamic_topology_sculpting)",
            },
        )
    )
    return PythonCode("\n".join(lines))


def build_flood_fill_dyntopo_code(request: DyntopoRequestVO) -> PythonCode:
    """Build Blender code for FR-Sculpting-003 flood_fill_dyntopo."""
    lines = mesh_preamble(request.object_name)
    lines.extend(ensure_sculpt_mode_lines())
    lines.extend(
        [
            f"detail_size = {float(request.detail_size)!r}",
            "if not bool(obj.use_dynamic_topology_sculpting):",
            "    bpy.ops.sculpt.dynamic_topology_toggle()",
            "sculpt = bpy.context.scene.tool_settings.sculpt",
            "sculpt.detail_size = detail_size",
            "bpy.ops.sculpt.detail_flood_fill()",
        ]
    )
    lines.extend(
        result_tail_lines(
            "flood_fill_dyntopo",
            "Dyntopo flood fill completed",
            fields={
                "sculpt_mode_active": "obj.mode == 'SCULPT'",
                "dyntopo_enabled": "bool(obj.use_dynamic_topology_sculpting)",
            },
        )
    )
    return PythonCode("\n".join(lines))
