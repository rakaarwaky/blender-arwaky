"""Sculpting utility: FR-Sculpting-005 sculpt mask code builders."""

from __future__ import annotations

import json

from modules.shared.src.taxonomy_core_vo import PythonCode

from .taxonomy_sculpting_vo import SculptMaskRequestVO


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


def build_init_mask_code(request: SculptMaskRequestVO) -> PythonCode:
    """Build Blender code for FR-Sculpting-005 init_mask."""
    lines = _mesh_preamble(request.object_name)
    lines.extend(_ensure_sculpt_mode_lines())
    lines.extend(
        [
            f"init_mode = {json.dumps(str(request.init_mode))}",
            "bpy.ops.sculpt.mask_init(mode=init_mode)",
            "result = {",
            "    'object_name': obj.name,",
            "    'operation': 'init_mask',",
            "    'changed': True,",
            "    'sculpt_mode_active': obj.mode == 'SCULPT',",
            "    'vertex_count': len(obj.data.vertices),",
            "    'face_count': len(obj.data.polygons),",
            "    'message': f'Mask initialized ({init_mode})',",
            "}",
            "print(json.dumps(result))",
        ]
    )
    return PythonCode("\n".join(lines))


def build_filter_mask_code(request: SculptMaskRequestVO) -> PythonCode:
    """Build Blender code for FR-Sculpting-005 filter_mask."""
    lines = _mesh_preamble(request.object_name)
    lines.extend(_ensure_sculpt_mode_lines())
    lines.extend(
        [
            f"filter_type = {json.dumps(str(request.filter_type))}",
            f"iterations = {int(request.iterations)!r}",
            "bpy.ops.sculpt.mask_filter(filter_type=filter_type, iterations=iterations)",
            "result = {",
            "    'object_name': obj.name,",
            "    'operation': 'filter_mask',",
            "    'changed': True,",
            "    'sculpt_mode_active': obj.mode == 'SCULPT',",
            "    'vertex_count': len(obj.data.vertices),",
            "    'face_count': len(obj.data.polygons),",
            "    'message': f'Mask filtered ({filter_type}, iterations={iterations})',",
            "}",
            "print(json.dumps(result))",
        ]
    )
    return PythonCode("\n".join(lines))


def build_mask_from_cavity_code(request: SculptMaskRequestVO) -> PythonCode:
    """Build Blender code for FR-Sculpting-005 mask_from_cavity."""
    lines = _mesh_preamble(request.object_name)
    lines.extend(_ensure_sculpt_mode_lines())
    lines.extend(
        [
            f"threshold = {float(request.threshold)!r}",
            "bpy.ops.sculpt.mask_from_cavity(factor=threshold)",
            "result = {",
            "    'object_name': obj.name,",
            "    'operation': 'mask_from_cavity',",
            "    'changed': True,",
            "    'sculpt_mode_active': obj.mode == 'SCULPT',",
            "    'vertex_count': len(obj.data.vertices),",
            "    'face_count': len(obj.data.polygons),",
            "    'message': f'Mask generated from cavity (threshold={threshold})',",
            "}",
            "print(json.dumps(result))",
        ]
    )
    return PythonCode("\n".join(lines))


def build_extract_masked_mesh_code(request: SculptMaskRequestVO) -> PythonCode:
    """Build Blender code for FR-Sculpting-005 extract_masked_mesh."""
    lines = _mesh_preamble(request.object_name)
    lines.extend(_ensure_sculpt_mode_lines())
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
            "result = {",
            "    'object_name': obj.name,",
            "    'operation': 'extract_masked_mesh',",
            "    'changed': True,",
            "    'sculpt_mode_active': obj.mode == 'SCULPT',",
            "    'extracted_object_name': extracted,",
            "    'vertex_count': len(obj.data.vertices),",
            "    'face_count': len(obj.data.polygons),",
            "    'message': f'Extracted masked mesh: {extracted}',",
            "}",
            "print(json.dumps(result))",
        ]
    )
    return PythonCode("\n".join(lines))
