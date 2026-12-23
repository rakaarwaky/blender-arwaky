"""Sculpting utility: FR-Sculpting-004 Multiresolution and remesh code builders."""

from __future__ import annotations

from modules.shared.src.taxonomy_core_vo import PythonCode

from .taxonomy_sculpting_code_builder_support import mesh_preamble, result_tail_lines
from .taxonomy_sculpting_vo import SculptRemeshRequestVO

_SCULPT_MODE_FIELD = {"sculpt_mode_active": "obj.mode == 'SCULPT'"}


def build_configure_multires_code(request: SculptRemeshRequestVO) -> PythonCode:
    """Build Blender code for FR-Sculpting-004 configure_multires."""
    lines = mesh_preamble(request.object_name)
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
        ]
    )
    lines.extend(
        result_tail_lines(
            "configure_multires",
            "Multiresolution modifier configured",
            fields=_SCULPT_MODE_FIELD,
        )
    )
    return PythonCode("\n".join(lines))


def build_subdivide_multires_code(request: SculptRemeshRequestVO) -> PythonCode:
    """Build Blender code for FR-Sculpting-004 subdivide_multires."""
    lines = mesh_preamble(request.object_name)
    lines.extend(
        [
            f"levels = {int(request.levels)!r}",
            "mod = next((m for m in obj.modifiers if m.type == 'MULTIRES'), None)",
            "if mod is None:",
            "    mod = obj.modifiers.new(name='Multires', type='MULTIRES')",
            "for _ in range(levels):",
            "    bpy.ops.object.multires_subdivide(modifier=mod.name, mode='CATMULL_CLARK')",
        ]
    )
    lines.extend(
        result_tail_lines(
            "subdivide_multires",
            f"Subdivided multires by {request.levels} levels",
            changed=request.levels > 0,
            fields=_SCULPT_MODE_FIELD,
        )
    )
    return PythonCode("\n".join(lines))


def build_voxel_remesh_code(request: SculptRemeshRequestVO) -> PythonCode:
    """Build Blender code for FR-Sculpting-004 voxel_remesh."""
    lines = mesh_preamble(request.object_name)
    lines.extend(
        [
            f"voxel_size = {float(request.voxel_size)!r}",
            f"preserve_volume = {bool(request.preserve_volume)!r}",
            "obj.data.remesh_voxel_size = voxel_size",
            "obj.data.use_remesh_preserve_volume = preserve_volume",
            "bpy.ops.object.voxel_remesh()",
        ]
    )
    lines.extend(
        result_tail_lines(
            "voxel_remesh",
            f"Voxel remesh completed at {request.voxel_size}",
            fields=_SCULPT_MODE_FIELD,
        )
    )
    return PythonCode("\n".join(lines))


def build_quad_remesh_code(request: SculptRemeshRequestVO) -> PythonCode:
    """Build Blender code for FR-Sculpting-004 quad_remesh."""
    lines = mesh_preamble(request.object_name)
    lines.extend(
        [
            f"target_faces = {int(request.target_faces)!r}",
            f"preserve_volume = {bool(request.preserve_volume)!r}",
            "bpy.ops.object.quadriflow_remesh(target_faces=target_faces, use_preserve_boundary=preserve_volume)",
        ]
    )
    lines.extend(
        result_tail_lines(
            "quad_remesh",
            f"Quad remesh completed with target {request.target_faces}",
            fields=_SCULPT_MODE_FIELD,
        )
    )
    return PythonCode("\n".join(lines))
