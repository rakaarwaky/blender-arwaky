"""Sculpting utility: Blender Python code builders.

Stateless technical functions that generate bounded Blender Python code
for Sculpting operations without exposing arbitrary code execution.
"""

from __future__ import annotations

import json

from modules.shared.src.taxonomy_core_vo import PythonCode

from .taxonomy_sculpting_vo import (
    DyntopoRequestVO,
    FaceSetRequestVO,
    SculptMaskRequestVO,
    SculptModeRequestVO,
    SculptRemeshRequestVO,
    SculptStrokeRequestVO,
)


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
    return [
        "if obj.mode != 'SCULPT':",
        "    bpy.ops.sculpt.sculptmode_toggle()",
    ]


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
    lines = _mesh_preamble(request.object_name)
    lines.extend(_ensure_sculpt_mode_lines())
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
            "result = {",
            "    'object_name': obj.name,",
            "    'operation': 'apply_brush_stroke',",
            "    'changed': True,",
            "    'sculpt_mode_active': obj.mode == 'SCULPT',",
            "    'vertex_count': len(obj.data.vertices),",
            "    'face_count': len(obj.data.polygons),",
            "    'message': f'Applied {brush_type} brush stroke',",
            "}",
            "print(json.dumps(result))",
        ]
    )
    return PythonCode("\n".join(lines))


def build_mesh_filter_code(request: SculptStrokeRequestVO) -> PythonCode:
    """Build Blender code for FR-Sculpting-002 apply_mesh_filter."""
    lines = _mesh_preamble(request.object_name)
    lines.extend(_ensure_sculpt_mode_lines())
    lines.extend(
        [
            f"filter_type = {json.dumps(str(request.filter_type))}",
            f"strength = {float(request.strength)!r}",
            "bpy.ops.sculpt.mesh_filter(type=filter_type, strength=strength)",
            "result = {",
            "    'object_name': obj.name,",
            "    'operation': 'apply_mesh_filter',",
            "    'changed': True,",
            "    'sculpt_mode_active': obj.mode == 'SCULPT',",
            "    'vertex_count': len(obj.data.vertices),",
            "    'face_count': len(obj.data.polygons),",
            "    'message': f'Applied mesh filter {filter_type}',",
            "}",
            "print(json.dumps(result))",
        ]
    )
    return PythonCode("\n".join(lines))


def build_cloth_filter_code(request: SculptStrokeRequestVO) -> PythonCode:
    """Build Blender code for FR-Sculpting-002 apply_cloth_filter."""
    lines = _mesh_preamble(request.object_name)
    lines.extend(_ensure_sculpt_mode_lines())
    lines.extend(
        [
            f"filter_type = {json.dumps(str(request.filter_type))}",
            f"strength = {float(request.strength)!r}",
            "bpy.ops.sculpt.cloth_filter(type=filter_type, strength=strength)",
            "result = {",
            "    'object_name': obj.name,",
            "    'operation': 'apply_cloth_filter',",
            "    'changed': True,",
            "    'sculpt_mode_active': obj.mode == 'SCULPT',",
            "    'vertex_count': len(obj.data.vertices),",
            "    'face_count': len(obj.data.polygons),",
            "    'message': f'Applied cloth filter {filter_type}',",
            "}",
            "print(json.dumps(result))",
        ]
    )
    return PythonCode("\n".join(lines))


def build_configure_dyntopo_code(request: DyntopoRequestVO) -> PythonCode:
    """Build Blender code for FR-Sculpting-003 configure_dyntopo."""
    lines = _mesh_preamble(request.object_name)
    lines.extend(_ensure_sculpt_mode_lines())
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
            "result = {",
            "    'object_name': obj.name,",
            "    'operation': 'configure_dyntopo',",
            "    'changed': True,",
            "    'sculpt_mode_active': obj.mode == 'SCULPT',",
            "    'dyntopo_enabled': bool(obj.use_dynamic_topology_sculpting),",
            "    'vertex_count': len(obj.data.vertices),",
            "    'face_count': len(obj.data.polygons),",
            "    'message': 'Dyntopo configured',",
            "}",
            "print(json.dumps(result))",
        ]
    )
    return PythonCode("\n".join(lines))


def build_flood_fill_dyntopo_code(request: DyntopoRequestVO) -> PythonCode:
    """Build Blender code for FR-Sculpting-003 flood_fill_dyntopo."""
    lines = _mesh_preamble(request.object_name)
    lines.extend(_ensure_sculpt_mode_lines())
    lines.extend(
        [
            f"detail_size = {float(request.detail_size)!r}",
            "if not bool(obj.use_dynamic_topology_sculpting):",
            "    bpy.ops.sculpt.dynamic_topology_toggle()",
            "sculpt = bpy.context.scene.tool_settings.sculpt",
            "sculpt.detail_size = detail_size",
            "bpy.ops.sculpt.detail_flood_fill()",
            "result = {",
            "    'object_name': obj.name,",
            "    'operation': 'flood_fill_dyntopo',",
            "    'changed': True,",
            "    'sculpt_mode_active': obj.mode == 'SCULPT',",
            "    'dyntopo_enabled': bool(obj.use_dynamic_topology_sculpting),",
            "    'vertex_count': len(obj.data.vertices),",
            "    'face_count': len(obj.data.polygons),",
            "    'message': 'Dyntopo flood fill completed',",
            "}",
            "print(json.dumps(result))",
        ]
    )
    return PythonCode("\n".join(lines))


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
            "before_names = set(bpy.data.objects.keys())",
            "bpy.ops.mesh.paint_mask_extract()",
            "after_names = set(bpy.data.objects.keys())",
            "created = sorted(after_names - before_names)",
            "extracted = created[0] if created else bpy.context.active_object.name",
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
            "before_names = set(bpy.data.objects.keys())",
            "bpy.ops.sculpt.face_set_extract()",
            "after_names = set(bpy.data.objects.keys())",
            "created = sorted(after_names - before_names)",
            "extracted = created[0] if created else bpy.context.active_object.name",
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
