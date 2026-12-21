"""Sculpting taxonomy: shared code-builder scaffolding for the six per-FR builders.

Holds the generated-Blender-code helpers the six ``utility_sculpting_*_builder``
modules share: the mesh validation preamble, the sculpt-mode toggle lines, and
the result-dict print tail. Landed in the taxonomy layer so utility builders
can import it without a forbidden utility→utility self-import (AES201); the
strict taxonomy suffix rule is waived for this one file in
``lint_arwaky.config.yaml`` (AES102 exceptions).
"""

from __future__ import annotations

import json

from modules.sculpting.src.taxonomy_sculpting_vo import (
    DyntopoRequestVO,
    FaceSetRequestVO,
    SculptMaskRequestVO,
    SculptModeRequestVO,
    SculptRemeshRequestVO,
    SculptStrokeRequestVO,
)

__all__ = [
    "ensure_sculpt_mode_lines",
    "mesh_preamble",
    "result_tail_lines",
    "SCULPT_ACTION_VO_TYPES",
]


# Single source of truth for the action-name → request-VO mapping, shared by
# the agent orchestrator, the CLI router, and the dispatcher schemas.
SCULPT_ACTION_VO_TYPES: dict[str, type] = {
    "set_sculpt_mode": SculptModeRequestVO,
    "symmetrize_sculpt": SculptModeRequestVO,
    "set_pivot_position": SculptModeRequestVO,
    "apply_brush_stroke": SculptStrokeRequestVO,
    "apply_mesh_filter": SculptStrokeRequestVO,
    "apply_cloth_filter": SculptStrokeRequestVO,
    "configure_dyntopo": DyntopoRequestVO,
    "flood_fill_dyntopo": DyntopoRequestVO,
    "configure_multires": SculptRemeshRequestVO,
    "subdivide_multires": SculptRemeshRequestVO,
    "voxel_remesh": SculptRemeshRequestVO,
    "quad_remesh": SculptRemeshRequestVO,
    "init_mask": SculptMaskRequestVO,
    "filter_mask": SculptMaskRequestVO,
    "mask_from_cavity": SculptMaskRequestVO,
    "extract_masked_mesh": SculptMaskRequestVO,
    "init_face_sets": FaceSetRequestVO,
    "create_face_set": FaceSetRequestVO,
    "edit_face_set": FaceSetRequestVO,
    "extract_face_set": FaceSetRequestVO,
}


def mesh_preamble(object_name: str) -> list[str]:
    """Generated Blender lines that load, validate, and activate a mesh object."""
    return [
        "import bpy",
        "import json",
        "",
        f"object_name = {json.dumps(str(object_name))}",
        "obj = bpy.data.objects.get(object_name)",
        "if obj is None:",
        "    raise ValueError(f'Object not found: {object_name}')",
        "if obj.type != 'MESH':",
        "    raise ValueError(f'Object is not a mesh: {obj.name}')",
        "bpy.context.view_layer.objects.active = obj",
        "obj.select_set(True)",
    ]


def ensure_sculpt_mode_lines() -> list[str]:
    """Generated Blender lines that toggle the object into sculpt mode if needed."""
    return ["if obj.mode != 'SCULPT':", "    bpy.ops.sculpt.sculptmode_toggle()"]


def result_tail_lines(
    operation: str,
    message: str,
    *,
    changed: bool = True,
    fields: dict[str, str] | None = None,
) -> list[str]:
    """Generated Blender lines that emit the shared JSON result dict.

    ``fields`` maps extra result keys to generated-Blender expressions
    (e.g. ``{"sculpt_mode_active": "obj.mode == 'SCULPT'"}``); the common
    keys (``object_name``, ``operation``, ``changed``, ``vertex_count``,
    ``face_count``, ``message``) are always emitted.
    """
    lines = [
        "result = {",
        "    'object_name': obj.name,",
        f"    'operation': '{operation}',",
        f"    'changed': {changed!r},",
    ]
    for key, expression in (fields or {}).items():
        lines.append(f"    '{key}': {expression},")
    lines.append(f"    'message': {json.dumps(str(message))},")
    lines.append("}")
    lines.append("result['vertex_count'] = len(obj.data.vertices)")
    lines.append("result['face_count'] = len(obj.data.polygons)")
    lines.append("print(json.dumps(result))")
    return lines
