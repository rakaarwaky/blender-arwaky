"""Sculpting utility: FR-Sculpting-006 sculpt face set code builders."""

from __future__ import annotations

import json

from modules.shared.src.taxonomy_core_vo import PythonCode

from .taxonomy_sculpting_code_builder_support import (
    ensure_sculpt_mode_lines,
    mesh_preamble,
    result_tail_lines,
)
from .taxonomy_sculpting_vo import FaceSetRequestVO


def build_init_face_sets_code(request: FaceSetRequestVO) -> PythonCode:
    """Build Blender code for FR-Sculpting-006 init_face_sets."""
    lines = mesh_preamble(request.object_name)
    lines.extend(ensure_sculpt_mode_lines())
    lines.extend(
        [
            f"init_mode = {json.dumps(str(request.init_mode))}",
            "bpy.ops.sculpt.face_sets_init(mode=init_mode)",
        ]
    )
    lines.extend(
        result_tail_lines(
            "init_face_sets",
            f"Face sets initialized ({request.init_mode})",
            fields={"sculpt_mode_active": "obj.mode == 'SCULPT'"},
        )
    )
    return PythonCode("\n".join(lines))


def build_create_face_set_code(request: FaceSetRequestVO) -> PythonCode:
    """Build Blender code for FR-Sculpting-006 create_face_set."""
    lines = mesh_preamble(request.object_name)
    lines.extend(ensure_sculpt_mode_lines())
    lines.extend(["bpy.ops.sculpt.face_sets_create(mode='MASKED')"])
    lines.extend(
        result_tail_lines(
            "create_face_set",
            "Face set created from mask",
            fields={"sculpt_mode_active": "obj.mode == 'SCULPT'"},
        )
    )
    return PythonCode("\n".join(lines))


def build_edit_face_set_code(request: FaceSetRequestVO) -> PythonCode:
    """Build Blender code for FR-Sculpting-006 edit_face_set."""
    lines = mesh_preamble(request.object_name)
    lines.extend(ensure_sculpt_mode_lines())
    lines.extend(
        [
            f"edit_mode = {json.dumps(str(request.edit_mode))}",
            f"strength = {float(request.strength)!r}",
            "bpy.ops.sculpt.face_set_edit(mode=edit_mode, strength=strength)",
        ]
    )
    lines.extend(
        result_tail_lines(
            "edit_face_set",
            f"Face set edited ({request.edit_mode})",
            fields={"sculpt_mode_active": "obj.mode == 'SCULPT'"},
        )
    )
    return PythonCode("\n".join(lines))


def build_extract_face_set_code(request: FaceSetRequestVO) -> PythonCode:
    """Build Blender code for FR-Sculpting-006 extract_face_set."""
    lines = mesh_preamble(request.object_name)
    lines.extend(ensure_sculpt_mode_lines())
    lines.extend(
        [
            f"requested_name = {json.dumps(str(request.extracted_name).strip())}",
            "before_names = set(bpy.data.objects.keys())",
            "bpy.ops.sculpt.face_set_extract()",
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
            "extract_face_set",
            "Extracted face set mesh",
            fields={
                "sculpt_mode_active": "obj.mode == 'SCULPT'",
                "extracted_object_name": "extracted",
            },
        )
    )
    return PythonCode("\n".join(lines))
