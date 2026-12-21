"""Sculpting utility: FR-Sculpting-005 sculpt mask code builders."""

from __future__ import annotations

import json

from modules.shared.src.taxonomy_core_vo import PythonCode

from .taxonomy_sculpting_code_builder_support import (
    ensure_sculpt_mode_lines,
    mesh_preamble,
    result_tail_lines,
)
from .taxonomy_sculpting_vo import SculptMaskRequestVO


def build_init_mask_code(request: SculptMaskRequestVO) -> PythonCode:
    """Build Blender code for FR-Sculpting-005 init_mask."""
    lines = mesh_preamble(request.object_name)
    lines.extend(ensure_sculpt_mode_lines())
    lines.extend(
        [
            f"init_mode = {json.dumps(str(request.init_mode))}",
            "bpy.ops.sculpt.mask_init(mode=init_mode)",
        ]
    )
    lines.extend(
        result_tail_lines(
            "init_mask",
            f"Mask initialized ({request.init_mode})",
            fields={"sculpt_mode_active": "obj.mode == 'SCULPT'"},
        )
    )
    return PythonCode("\n".join(lines))


def build_filter_mask_code(request: SculptMaskRequestVO) -> PythonCode:
    """Build Blender code for FR-Sculpting-005 filter_mask."""
    lines = mesh_preamble(request.object_name)
    lines.extend(ensure_sculpt_mode_lines())
    lines.extend(
        [
            f"filter_type = {json.dumps(str(request.filter_type))}",
            f"iterations = {int(request.iterations)!r}",
            "bpy.ops.sculpt.mask_filter(filter_type=filter_type, iterations=iterations)",
        ]
    )
    lines.extend(
        result_tail_lines(
            "filter_mask",
            f"Mask filtered ({request.filter_type}, iterations={request.iterations})",
            fields={"sculpt_mode_active": "obj.mode == 'SCULPT'"},
        )
    )
    return PythonCode("\n".join(lines))


def build_mask_from_cavity_code(request: SculptMaskRequestVO) -> PythonCode:
    """Build Blender code for FR-Sculpting-005 mask_from_cavity."""
    lines = mesh_preamble(request.object_name)
    lines.extend(ensure_sculpt_mode_lines())
    lines.extend(
        [
            f"threshold = {float(request.threshold)!r}",
            "bpy.ops.sculpt.mask_from_cavity(factor=threshold)",
        ]
    )
    lines.extend(
        result_tail_lines(
            "mask_from_cavity",
            f"Mask generated from cavity (threshold={request.threshold})",
            fields={"sculpt_mode_active": "obj.mode == 'SCULPT'"},
        )
    )
    return PythonCode("\n".join(lines))


def build_extract_masked_mesh_code(request: SculptMaskRequestVO) -> PythonCode:
    """Build Blender code for FR-Sculpting-005 extract_masked_mesh."""
    lines = mesh_preamble(request.object_name)
    lines.extend(ensure_sculpt_mode_lines())
    lines.extend(
        [
            f"requested_name = {json.dumps(str(request.extracted_name).strip())}",
            "before_names = set(bpy.data.objects.keys())",
            "bpy.ops.mesh.paint_mask_extract()",
            "after_names = set(bpy.data.objects.keys())",
            "created = sorted(after_names - before_names)",
            "extracted = created[0] if created else bpy.context.active_object.name",
            "if requested_name and extracted in bpy.data.objects:",
            "    bpy.data.objects[extracted].name = requested_name",
            "    extracted = bpy.data.objects[requested_name].name",
        ]
    )
    lines.extend(
        result_tail_lines(
            "extract_masked_mesh",
            "Extracted masked mesh",
            fields={
                "sculpt_mode_active": "obj.mode == 'SCULPT'",
                "extracted_object_name": "extracted",
            },
        )
    )
    return PythonCode("\n".join(lines))
