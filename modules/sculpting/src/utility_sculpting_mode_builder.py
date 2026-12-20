"""Sculpting utility: FR-Sculpting-001 mode, symmetry, and pivot code builders."""

from __future__ import annotations

import json

from modules.shared.src.taxonomy_core_vo import PythonCode

from .taxonomy_sculpting_vo import SculptModeRequestVO


def _mesh_preamble(object_name: str) -> list[str]:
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


def _ensure_sculpt_mode_lines() -> list[str]:
    return ["if obj.mode != 'SCULPT':", "    bpy.ops.sculpt.sculptmode_toggle()"]


def build_set_sculpt_mode_code(request: SculptModeRequestVO) -> PythonCode:
    """Build Blender code for FR-Sculpting-001 set_sculpt_mode."""
    lines = _mesh_preamble(request.object_name)
    lines.extend(
        [
            f"target_enabled = {bool(request.enabled)!r}",
            f"sym_x = {bool(request.symmetry_x)!r}",
            f"sym_y = {bool(request.symmetry_y)!r}",
            f"sym_z = {bool(request.symmetry_z)!r}",
            f"optimize_flag = {bool(request.optimize)!r}",
            "if target_enabled and obj.mode != 'SCULPT':",
            "    bpy.ops.sculpt.sculptmode_toggle()",
            "elif not target_enabled and obj.mode == 'SCULPT':",
            "    bpy.ops.sculpt.sculptmode_toggle()",
            "sculpt = bpy.context.scene.tool_settings.sculpt",
            "sculpt.use_symmetry_x = sym_x",
            "sculpt.use_symmetry_y = sym_y",
            "sculpt.use_symmetry_z = sym_z",
            "if optimize_flag and obj.mode == 'SCULPT':",
            "    bpy.ops.sculpt.optimize()",
            "result = {",
            "    'object_name': obj.name,",
            "    'operation': 'set_sculpt_mode',",
            "    'changed': True,",
            "    'sculpt_mode_active': obj.mode == 'SCULPT',",
            "    'symmetry_axes': [bool(sculpt.use_symmetry_x), bool(sculpt.use_symmetry_y), bool(sculpt.use_symmetry_z)],",
            "    'vertex_count': len(obj.data.vertices),",
            "    'face_count': len(obj.data.polygons),",
            "    'message': 'Sculpt mode updated',",
            "}",
            "print(json.dumps(result))",
        ]
    )
    return PythonCode("\n".join(lines))


def build_symmetrize_sculpt_code(request: SculptModeRequestVO) -> PythonCode:
    """Build Blender code for FR-Sculpting-001 symmetrize_sculpt."""
    lines = _mesh_preamble(request.object_name)
    lines.extend(_ensure_sculpt_mode_lines())
    lines.extend(
        [
            f"direction = {json.dumps(str(request.direction))}",
            "sculpt = bpy.context.scene.tool_settings.sculpt",
            "sculpt.symmetrize_direction = direction",
            "bpy.ops.sculpt.symmetrize()",
            "result = {",
            "    'object_name': obj.name,",
            "    'operation': 'symmetrize_sculpt',",
            "    'changed': True,",
            "    'sculpt_mode_active': obj.mode == 'SCULPT',",
            "    'symmetry_axes': [bool(sculpt.use_symmetry_x), bool(sculpt.use_symmetry_y), bool(sculpt.use_symmetry_z)],",
            "    'vertex_count': len(obj.data.vertices),",
            "    'face_count': len(obj.data.polygons),",
            "    'message': f'Mesh symmetrized along {direction}',",
            "}",
            "print(json.dumps(result))",
        ]
    )
    return PythonCode("\n".join(lines))


def build_set_pivot_position_code(request: SculptModeRequestVO) -> PythonCode:
    """Build Blender code for FR-Sculpting-001 set_pivot_position."""
    lines = _mesh_preamble(request.object_name)
    lines.extend(_ensure_sculpt_mode_lines())
    lines.extend(
        [
            f"pivot_mode = {json.dumps(str(request.pivot_mode))}",
            "bpy.ops.sculpt.set_pivot_position(mode=pivot_mode)",
            "sculpt = bpy.context.scene.tool_settings.sculpt",
            "result = {",
            "    'object_name': obj.name,",
            "    'operation': 'set_pivot_position',",
            "    'changed': True,",
            "    'sculpt_mode_active': obj.mode == 'SCULPT',",
            "    'symmetry_axes': [bool(sculpt.use_symmetry_x), bool(sculpt.use_symmetry_y), bool(sculpt.use_symmetry_z)],",
            "    'vertex_count': len(obj.data.vertices),",
            "    'face_count': len(obj.data.polygons),",
            "    'message': f'Sculpt pivot set to {pivot_mode}',",
            "}",
            "print(json.dumps(result))",
        ]
    )
    return PythonCode("\n".join(lines))
