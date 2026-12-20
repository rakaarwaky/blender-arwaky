"""Sculpting utility: FR-Sculpting-004 Multiresolution and remesh code builders."""

from __future__ import annotations

import json

from modules.shared.src.taxonomy_core_vo import PythonCode

from .taxonomy_sculpting_vo import SculptRemeshRequestVO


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


def build_configure_multires_code(request: SculptRemeshRequestVO) -> PythonCode:
    """Build Blender code for FR-Sculpting-004 configure_multires."""
    lines = _mesh_preamble(request.object_name)
    lines.extend(
        [
            f"levels = {int(request.levels)!r}",
            f"sculpt_levels = {int(request.sculpt_levels)!r}",
            f"render_levels = {int(request.render_levels)!r}",
            "mod = next((m for m in obj.modifiers if m.type == 'MULTIRES'), None)",
            "if mod is None:",
            "    mod = obj.modifiers.new(name='Multires', type='MULTIRES')",
            "mod.levels = levels",
            "mod.sculpt_levels = sculpt_levels",
            "mod.render_levels = render_levels",
            "result = {",
            "    'object_name': obj.name,",
            "    'operation': 'configure_multires',",
            "    'changed': True,",
            "    'sculpt_mode_active': obj.mode == 'SCULPT',",
            "    'vertex_count': len(obj.data.vertices),",
            "    'face_count': len(obj.data.polygons),",
            "    'message': 'Multiresolution modifier configured',",
            "}",
            "print(json.dumps(result))",
        ]
    )
    return PythonCode("\n".join(lines))


def build_subdivide_multires_code(request: SculptRemeshRequestVO) -> PythonCode:
    """Build Blender code for FR-Sculpting-004 subdivide_multires."""
    lines = _mesh_preamble(request.object_name)
    lines.extend(
        [
            f"levels = {int(request.levels)!r}",
            "mod = next((m for m in obj.modifiers if m.type == 'MULTIRES'), None)",
            "if mod is None:",
            "    mod = obj.modifiers.new(name='Multires', type='MULTIRES')",
            "for _ in range(levels):",
            "    bpy.ops.object.multires_subdivide(modifier=mod.name, mode='CATMULL_CLARK')",
            "result = {",
            "    'object_name': obj.name,",
            "    'operation': 'subdivide_multires',",
            "    'changed': levels > 0,",
            "    'sculpt_mode_active': obj.mode == 'SCULPT',",
            "    'vertex_count': len(obj.data.vertices),",
            "    'face_count': len(obj.data.polygons),",
            "    'message': f'Subdivided multires by {levels} levels',",
            "}",
            "print(json.dumps(result))",
        ]
    )
    return PythonCode("\n".join(lines))


def build_voxel_remesh_code(request: SculptRemeshRequestVO) -> PythonCode:
    """Build Blender code for FR-Sculpting-004 voxel_remesh."""
    lines = _mesh_preamble(request.object_name)
    lines.extend(
        [
            f"voxel_size = {float(request.voxel_size)!r}",
            f"preserve_volume = {bool(request.preserve_volume)!r}",
            "obj.data.remesh_voxel_size = voxel_size",
            "obj.data.use_remesh_preserve_volume = preserve_volume",
            "bpy.ops.object.voxel_remesh()",
            "result = {",
            "    'object_name': obj.name,",
            "    'operation': 'voxel_remesh',",
            "    'changed': True,",
            "    'sculpt_mode_active': obj.mode == 'SCULPT',",
            "    'vertex_count': len(obj.data.vertices),",
            "    'face_count': len(obj.data.polygons),",
            "    'message': f'Voxel remesh completed at {voxel_size}',",
            "}",
            "print(json.dumps(result))",
        ]
    )
    return PythonCode("\n".join(lines))


def build_quad_remesh_code(request: SculptRemeshRequestVO) -> PythonCode:
    """Build Blender code for FR-Sculpting-004 quad_remesh."""
    lines = _mesh_preamble(request.object_name)
    lines.extend(
        [
            f"target_faces = {int(request.target_faces)!r}",
            f"preserve_volume = {bool(request.preserve_volume)!r}",
            "bpy.ops.object.quadriflow_remesh(target_faces=target_faces, use_preserve_boundary=preserve_volume)",
            "result = {",
            "    'object_name': obj.name,",
            "    'operation': 'quad_remesh',",
            "    'changed': True,",
            "    'sculpt_mode_active': obj.mode == 'SCULPT',",
            "    'vertex_count': len(obj.data.vertices),",
            "    'face_count': len(obj.data.polygons),",
            "    'message': f'Quad remesh completed with target {target_faces}',",
            "}",
            "print(json.dumps(result))",
        ]
    )
    return PythonCode("\n".join(lines))
