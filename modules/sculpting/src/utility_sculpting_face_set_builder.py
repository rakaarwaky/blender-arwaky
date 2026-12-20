"""Sculpting utility: FR-Sculpting-006 sculpt face set code builders."""

from __future__ import annotations

import json

from modules.shared.src.taxonomy_core_vo import PythonCode

from .taxonomy_sculpting_vo import FaceSetRequestVO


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


def build_init_face_sets_code(request: FaceSetRequestVO) -> PythonCode:
    """Build Blender code for FR-Sculpting-006 init_face_sets."""
    lines = _mesh_preamble(request.object_name)
    lines.extend(_ensure_sculpt_mode_lines())
    lines.extend(
        [
            f"init_mode = {json.dumps(str(request.init_mode))}",
            "bpy.ops.sculpt.face_sets_init(mode=init_mode)",
            "result = {",
            "    'object_name': obj.name,",
            "    'operation': 'init_face_sets',",
            "    'changed': True,",
            "    'sculpt_mode_active': obj.mode == 'SCULPT',",
            "    'vertex_count': len(obj.data.vertices),",
            "    'face_count': len(obj.data.polygons),",
            "    'message': f'Face sets initialized ({init_mode})',",
            "}",
            "print(json.dumps(result))",
        ]
    )
    return PythonCode("\n".join(lines))


def build_create_face_set_code(request: FaceSetRequestVO) -> PythonCode:
    """Build Blender code for FR-Sculpting-006 create_face_set."""
    lines = _mesh_preamble(request.object_name)
    lines.extend(_ensure_sculpt_mode_lines())
    lines.extend(
        [
            "bpy.ops.sculpt.face_sets_create(mode='MASKED')",
            "result = {",
            "    'object_name': obj.name,",
            "    'operation': 'create_face_set',",
            "    'changed': True,",
            "    'sculpt_mode_active': obj.mode == 'SCULPT',",
            "    'vertex_count': len(obj.data.vertices),",
            "    'face_count': len(obj.data.polygons),",
            "    'message': 'Face set created from mask',",
            "}",
            "print(json.dumps(result))",
        ]
    )
    return PythonCode("\n".join(lines))


def build_edit_face_set_code(request: FaceSetRequestVO) -> PythonCode:
    """Build Blender code for FR-Sculpting-006 edit_face_set."""
    lines = _mesh_preamble(request.object_name)
    lines.extend(_ensure_sculpt_mode_lines())
    lines.extend(
        [
            f"edit_mode = {json.dumps(str(request.edit_mode))}",
            f"strength = {float(request.strength)!r}",
            "bpy.ops.sculpt.face_set_edit(mode=edit_mode, strength=strength)",
            "result = {",
            "    'object_name': obj.name,",
            "    'operation': 'edit_face_set',",
            "    'changed': True,",
            "    'sculpt_mode_active': obj.mode == 'SCULPT',",
            "    'vertex_count': len(obj.data.vertices),",
            "    'face_count': len(obj.data.polygons),",
            "    'message': f'Face set edited ({edit_mode})',",
            "}",
            "print(json.dumps(result))",
        ]
    )
    return PythonCode("\n".join(lines))


def build_extract_face_set_code(request: FaceSetRequestVO) -> PythonCode:
    """Build Blender code for FR-Sculpting-006 extract_face_set."""
    lines = _mesh_preamble(request.object_name)
    lines.extend(_ensure_sculpt_mode_lines())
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
            "result = {",
            "    'object_name': obj.name,",
            "    'operation': 'extract_face_set',",
            "    'changed': True,",
            "    'sculpt_mode_active': obj.mode == 'SCULPT',",
            "    'extracted_object_name': extracted,",
            "    'vertex_count': len(obj.data.vertices),",
            "    'face_count': len(obj.data.polygons),",
            "    'message': f'Extracted face set mesh: {extracted}',",
            "}",
            "print(json.dumps(result))",
        ]
    )
    return PythonCode("\n".join(lines))
