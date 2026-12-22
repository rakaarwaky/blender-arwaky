"""Stateless Blender Python code builders and response parsers for modeling.

Utility layer: pure functions, depends only on taxonomy and stdlib.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from typing import Any

from .taxonomy_modeling_error import ModelingError, ModelingErrorCategory


def _malformed(key: str, detail: str) -> ModelingError:
    """Build a GATEWAY_FAILURE domain error for a malformed gateway payload."""
    return ModelingError(
        category=ModelingErrorCategory.GATEWAY_FAILURE,
        message=f"Malformed gateway payload: '{key}' {detail}",
    )


async def execute_gateway_code(code_executor: Any, code: str) -> dict[str, Any]:
    """Execute Blender Python code via the gateway and normalize the result."""
    try:
        raw = await code_executor.execute_blender_code(code)
    except ValueError:
        raise
    except Exception as exc:
        raise ModelingError(
            category=ModelingErrorCategory.GATEWAY_FAILURE,
            message=f"Gateway execution failed: {exc}",
        ) from exc
    return parse_gateway_result(raw)


def parse_int(data: Mapping[str, Any], key: str, default: int = 0) -> int:
    """Safely parse a required/defaulted integer field from a gateway payload."""
    if key not in data:
        return default
    value = data[key]
    if value is None or isinstance(value, bool):
        raise _malformed(key, f"must be an integer, got {value!r}")
    try:
        return int(value)
    except (TypeError, ValueError) as exc:
        raise _malformed(key, f"is not an integer: {value!r}") from exc


def parse_optional_int(data: Mapping[str, Any], key: str) -> int | None:
    """Safely parse an optional integer field from a gateway payload."""
    value = data.get(key)
    if value is None:
        return None
    if isinstance(value, bool):
        raise _malformed(key, f"must be an integer, got {value!r}")
    try:
        return int(value)
    except (TypeError, ValueError) as exc:
        raise _malformed(key, f"is not an integer: {value!r}") from exc


def parse_vector3(
    data: Mapping[str, Any],
    key: str,
    default: tuple[float, float, float] = (0.0, 0.0, 0.0),
) -> tuple[float, float, float]:
    """Safely parse a 3-element numeric vector from a gateway payload."""
    if key not in data:
        return default
    value = data[key]
    if not isinstance(value, (list, tuple)) or len(value) != 3:
        raise _malformed(key, f"must be a 3-element sequence, got {value!r}")
    try:
        return (float(value[0]), float(value[1]), float(value[2]))
    except (TypeError, ValueError) as exc:
        raise _malformed(key, f"has non-numeric element: {value!r}") from exc


def parse_gateway_result(raw: object) -> dict[str, Any]:
    """Normalize a gateway execution result into a dictionary.

    Unwraps a frozen ``ExecutionResult`` gateway payload (``data``/``error``)
    and any ``output``-attribute carrier. Raises ``ModelingError`` (categorized
    GATEWAY_FAILURE) when the gateway returns an invalid payload, and ValueError
    when Blender reports a domain validation error (missing or non-mesh object).
    """
    payload: object = raw
    if not isinstance(payload, Mapping) and hasattr(payload, "data") and hasattr(payload, "error"):
        # Structural check for the gateway's frozen ExecutionResult
        # (modules/gateway .../taxonomy_gateway_vo.ExecutionResult).
        if payload.error:
            raise ModelingError(
                category=ModelingErrorCategory.GATEWAY_FAILURE,
                message=f"Gateway execution error: {payload.error}",
            )
        payload = payload.data
    elif hasattr(payload, "output"):
        payload = payload.output

    if isinstance(payload, str):
        try:
            payload = json.loads(payload)
        except json.JSONDecodeError as exc:
            raise ModelingError(
                category=ModelingErrorCategory.GATEWAY_FAILURE,
                message=f"Gateway returned invalid JSON payload: {exc}",
            ) from exc

    if not isinstance(payload, Mapping):
        raise ModelingError(
            category=ModelingErrorCategory.GATEWAY_FAILURE,
            message="Gateway returned a non-mapping modeling result",
        )

    data = dict(payload)
    if data.get("executed") is True and "result" in data:
        inner = data["result"]
        if isinstance(inner, str):
            try:
                inner = json.loads(inner)
            except json.JSONDecodeError as exc:
                raise ModelingError(
                    category=ModelingErrorCategory.GATEWAY_FAILURE,
                    message=f"Gateway returned invalid JSON payload: {exc}",
                ) from exc
        if not isinstance(inner, Mapping):
            raise ModelingError(
                category=ModelingErrorCategory.GATEWAY_FAILURE,
                message="Gateway returned a non-mapping modeling result",
            )
        data = dict(inner)

    if "error" in data and data["error"]:
        error_type = str(data.get("error_type", ""))
        message = str(data["error"])
        if error_type == "ValueError":
            raise ValueError(message)
        raise ModelingError(category=ModelingErrorCategory.GATEWAY_FAILURE, message=message)
    return data


def build_mesh_inspection_code(object_name: str, limit: int, validate: bool) -> str:
    """Build Blender Python code for FR-Modeling-001 mesh inspection."""
    return (
        "import json\n"
        "import bpy\n"
        f"obj_name = {json.dumps(object_name)}\n"
        f"limit = {int(limit)}\n"
        f"run_validate = {bool(validate)}\n"
        "obj = bpy.data.objects.get(obj_name)\n"
        "if obj is None:\n"
        "    raise ValueError(f'Object not found: {obj_name}')\n"
        "if obj.type != 'MESH':\n"
        "    raise ValueError(f'Object is not a MESH: {obj.name}')\n"
        "mesh = obj.data\n"
        "tri_count = sum(max(0, len(p.vertices) - 2) for p in mesh.polygons)\n"
        "bbox = [tuple(float(c) for c in corner) for corner in obj.bound_box]\n"
        "bmin = tuple(min(c[i] for c in bbox) for i in range(3)) if bbox else (0.0, 0.0, 0.0)\n"
        "bmax = tuple(max(c[i] for c in bbox) for i in range(3)) if bbox else (0.0, 0.0, 0.0)\n"
        "non_manifold = [e.index for e in mesh.edges if not e.is_manifold][:limit]\n"
        "manifold_count = len(mesh.edges) - len([e for e in mesh.edges if not e.is_manifold])\n"
        "issues = []\n"
        "valid = True\n"
        "if run_validate:\n"
        "    invalid_found = bool(mesh.validate(verbose=False))\n"
        "    if invalid_found:\n"
        "        issues.append('mesh_validate_corrected_geometry')\n"
        "    if non_manifold:\n"
        "        issues.append(f'non_manifold_edges:{len(non_manifold)}')\n"
        "    valid = not invalid_found and not non_manifold\n"
        "result = {\n"
        "    'object_name': obj.name,\n"
        "    'vertex_count': len(mesh.vertices),\n"
        "    'edge_count': len(mesh.edges),\n"
        "    'polygon_count': len(mesh.polygons),\n"
        "    'triangle_count': tri_count,\n"
        "    'bounds_min': list(bmin),\n"
        "    'bounds_max': list(bmax),\n"
        "    'manifold_edge_count': manifold_count,\n"
        "    'non_manifold_edge_count': len(non_manifold),\n"
        "    'valid': valid,\n"
        "    'issues': issues,\n"
        "}\n"
        "print(json.dumps(result))\n"
    )


def build_primitive_creation_code(
    primitive_type: str,
    name: str,
    location: tuple[float, float, float],
    size: float,
    segments: int,
) -> str:
    """Build Blender Python code for FR-Modeling-002 primitive creation."""
    return (
        "import json\n"
        "import bpy\n"
        f"ptype = {json.dumps(primitive_type)}\n"
        f"target_name = {json.dumps(name)}\n"
        f"loc = ({location[0]}, {location[1]}, {location[2]})\n"
        f"size = {size}\n"
        f"segments = {segments}\n"
        "ops_map = {\n"
        "    'CUBE': lambda: bpy.ops.mesh.primitive_cube_add(size=size, location=loc),\n"
        "    'SPHERE': lambda: bpy.ops.mesh.primitive_uv_sphere_add(radius=size / 2.0, segments=segments, ring_count=max(3, segments // 2), location=loc),\n"
        "    'CYLINDER': lambda: bpy.ops.mesh.primitive_cylinder_add(radius=size / 2.0, depth=size, vertices=segments, location=loc),\n"
        "    'CONE': lambda: bpy.ops.mesh.primitive_cone_add(radius1=size / 2.0, depth=size, vertices=segments, location=loc),\n"
        "    'TORUS': lambda: bpy.ops.mesh.primitive_torus_add(major_radius=size / 2.0, minor_radius=size / 6.0, major_segments=segments, minor_segments=max(3, segments // 2), location=loc),\n"
        "    'PLANE': lambda: bpy.ops.mesh.primitive_plane_add(size=size, location=loc),\n"
        "    'GRID': lambda: bpy.ops.mesh.primitive_grid_add(size=size, x_subdivisions=segments, y_subdivisions=segments, location=loc),\n"
        "    'CIRCLE': lambda: bpy.ops.mesh.primitive_circle_add(radius=size / 2.0, vertices=segments, location=loc),\n"
        "    'MONKEY': lambda: bpy.ops.mesh.primitive_monkey_add(size=size, location=loc),\n"
        "    'EMPTY': lambda: bpy.ops.object.empty_add(radius=size / 2.0, location=loc),\n"
        "    'LIGHT': lambda: bpy.ops.object.light_add(type='POINT', radius=size / 2.0, location=loc),\n"
        "    'CAMERA': lambda: bpy.ops.object.camera_add(location=loc),\n"
        "}\n"
        "ops_map[ptype]()\n"
        "obj = bpy.context.active_object\n"
        "if target_name and obj is not None:\n"
        "    obj.name = target_name\n"
        "vcount = len(obj.data.vertices) if obj and obj.type == 'MESH' else None\n"
        "fcount = len(obj.data.polygons) if obj and obj.type == 'MESH' else None\n"
        "result = {\n"
        "    'object_name': obj.name if obj else target_name,\n"
        "    'operation': 'create_primitive',\n"
        "    'changed': True,\n"
        "    'vertex_count': vcount,\n"
        "    'face_count': fcount,\n"
        "}\n"
        "print(json.dumps(result))\n"
    )


def build_topology_edit_code(
    object_name: str,
    operation: str,
    selection_indices: tuple[int, ...],
    offset: float,
    cuts: int,
    segments: int,
) -> str:
    """Build Blender Python code for FR-Modeling-003 topology editing."""
    return (
        "import json\n"
        "import bpy\n"
        f"obj_name = {json.dumps(object_name)}\n"
        f"op = {json.dumps(operation)}\n"
        f"indices = {tuple(selection_indices)!r}\n"
        f"offset = {offset}\n"
        f"cuts = {cuts}\n"
        f"segments = {segments}\n"
        "obj = bpy.data.objects.get(obj_name)\n"
        "if obj is None:\n"
        "    raise ValueError(f'Object not found: {obj_name}')\n"
        "if obj.type != 'MESH':\n"
        "    raise ValueError(f'Object is not a MESH: {obj.name}')\n"
        "bpy.context.view_layer.objects.active = obj\n"
        "prev_mode = obj.mode\n"
        "try:\n"
        "    bpy.ops.object.mode_set(mode='EDIT')\n"
        "    bpy.ops.mesh.select_all(action='DESELECT' if indices else 'SELECT')\n"
        "    if indices:\n"
        "        bpy.ops.object.mode_set(mode='OBJECT')\n"
        "        for i in indices:\n"
        "            if i < len(obj.data.polygons):\n"
        "                obj.data.polygons[i].select = True\n"
        "        bpy.ops.object.mode_set(mode='EDIT')\n"
        "    if op == 'extrude':\n"
        "        bpy.ops.mesh.extrude_region_move(TRANSFORM_OT_translate={'value': (0.0, 0.0, offset)})\n"
        "    elif op == 'inset':\n"
        "        bpy.ops.mesh.inset(thickness=offset)\n"
        "    elif op == 'bevel':\n"
        "        bpy.ops.mesh.bevel(offset=offset, segments=segments)\n"
        "    elif op == 'subdivide':\n"
        "        bpy.ops.mesh.subdivide(number_cuts=cuts)\n"
        "    elif op == 'bridge_loops':\n"
        "        bpy.ops.mesh.bridge_edge_loops(number_cuts=cuts)\n"
        "finally:\n"
        "    bpy.ops.object.mode_set(mode=prev_mode if prev_mode in ('OBJECT', 'EDIT') else 'OBJECT')\n"
        "result = {\n"
        "    'object_name': obj.name,\n"
        "    'operation': op,\n"
        "    'changed': True,\n"
        "    'vertex_count': len(obj.data.vertices),\n"
        "    'face_count': len(obj.data.polygons),\n"
        "}\n"
        "print(json.dumps(result))\n"
    )


def build_mesh_cleanup_code(
    object_name: str,
    operation: str,
    merge_distance: float,
    sides: int,
) -> str:
    """Build Blender Python code for FR-Modeling-004 mesh cleanup."""
    return (
        "import json\n"
        "import bpy\n"
        f"obj_name = {json.dumps(object_name)}\n"
        f"op = {json.dumps(operation)}\n"
        f"merge_distance = {merge_distance}\n"
        f"sides = {sides}\n"
        "obj = bpy.data.objects.get(obj_name)\n"
        "if obj is None:\n"
        "    raise ValueError(f'Object not found: {obj_name}')\n"
        "if obj.type != 'MESH':\n"
        "    raise ValueError(f'Object is not a MESH: {obj.name}')\n"
        "before_v = len(obj.data.vertices)\n"
        "before_f = len(obj.data.polygons)\n"
        "bpy.context.view_layer.objects.active = obj\n"
        "prev_mode = obj.mode\n"
        "try:\n"
        "    bpy.ops.object.mode_set(mode='EDIT')\n"
        "    bpy.ops.mesh.select_all(action='SELECT')\n"
        "    if op == 'merge_by_distance':\n"
        "        bpy.ops.mesh.remove_doubles(threshold=merge_distance)\n"
        "    elif op == 'dissolve_degenerate':\n"
        "        bpy.ops.mesh.dissolve_degenerate(threshold=merge_distance)\n"
        "    elif op == 'fill_holes':\n"
        "        bpy.ops.mesh.fill_holes(sides=sides)\n"
        "    elif op == 'convert_tris_quads':\n"
        "        if sides == 3:\n"
        "            bpy.ops.mesh.quads_convert_to_tris()\n"
        "        else:\n"
        "            bpy.ops.mesh.tris_convert_to_quads()\n"
        "finally:\n"
        "    bpy.ops.object.mode_set(mode=prev_mode if prev_mode in ('OBJECT', 'EDIT') else 'OBJECT')\n"
        "after_v = len(obj.data.vertices)\n"
        "after_f = len(obj.data.polygons)\n"
        "removed_v = max(0, before_v - after_v)\n"
        "removed_f = max(0, before_f - after_f)\n"
        "converted_f = abs(before_f - after_f) if op == 'convert_tris_quads' else 0\n"
        "result = {\n"
        "    'object_name': obj.name,\n"
        "    'operation': op,\n"
        "    'changed': (before_v != after_v) or (before_f != after_f),\n"
        "    'removed_vertices': removed_v,\n"
        "    'removed_faces': removed_f,\n"
        "    'converted_faces': converted_f,\n"
        "}\n"
        "print(json.dumps(result))\n"
    )


def build_normals_code(
    object_name: str,
    operation: str,
    inside: bool,
    smooth: bool,
    angle_degrees: float | None,
) -> str:
    """Build Blender Python code for FR-Modeling-005 normal control."""
    return (
        "import json\n"
        "import math\n"
        "import bpy\n"
        f"obj_name = {json.dumps(object_name)}\n"
        f"op = {json.dumps(operation)}\n"
        f"inside = {bool(inside)}\n"
        f"smooth = {bool(smooth)}\n"
        f"angle_degrees = {angle_degrees!r}\n"
        "obj = bpy.data.objects.get(obj_name)\n"
        "if obj is None:\n"
        "    raise ValueError(f'Object not found: {obj_name}')\n"
        "if obj.type != 'MESH':\n"
        "    raise ValueError(f'Object is not a MESH: {obj.name}')\n"
        "bpy.context.view_layer.objects.active = obj\n"
        "if op in ('recalculate_normals', 'flip_normals'):\n"
        "    prev_mode = obj.mode\n"
        "    try:\n"
        "        bpy.ops.object.mode_set(mode='EDIT')\n"
        "        bpy.ops.mesh.select_all(action='SELECT')\n"
        "        if op == 'recalculate_normals':\n"
        "            bpy.ops.mesh.normals_make_consistent(inside=inside)\n"
        "        else:\n"
        "            bpy.ops.mesh.flip_normals()\n"
        "    finally:\n"
        "        bpy.ops.object.mode_set(mode=prev_mode if prev_mode in ('OBJECT', 'EDIT') else 'OBJECT')\n"
        "elif op == 'set_shading':\n"
        "    if smooth:\n"
        "        bpy.ops.object.shade_smooth()\n"
        "    else:\n"
        "        bpy.ops.object.shade_flat()\n"
        "    if angle_degrees is not None and smooth:\n"
        "        bpy.ops.object.shade_auto_smooth(angle=math.radians(angle_degrees))\n"
        "result = {\n"
        "    'object_name': obj.name,\n"
        "    'operation': op,\n"
        "    'changed': True,\n"
        "}\n"
        "print(json.dumps(result))\n"
    )


def build_mesh_transform_code(
    object_name: str,
    operation: str,
    vector: tuple[float, float, float],
    origin_type: str,
    axis: str,
) -> str:
    """Build Blender Python code for FR-Modeling-006 mesh transforms."""
    return "\n".join(
        [
            "import json",
            "import bpy",
            f"obj_name = {json.dumps(object_name)}",
            f"op = {json.dumps(operation)}",
            f"tvec = ({vector[0]}, {vector[1]}, {vector[2]})",
            f"origin_type = {json.dumps(origin_type)}",
            f"sym_axis = {json.dumps(axis)}",
            "obj = bpy.data.objects.get(obj_name)",
            "if obj is None:",
            f"    raise ValueError(f'Object not found: {object_name}')",
            "if obj.type != 'MESH':",
            f"    raise ValueError(f'Object is not a MESH: {object_name}')",
            "bpy.context.view_layer.objects.active = obj",
            "prev_mode = obj.mode",
            "try:",
            "    if op == 'transform_geometry':",
            "        bpy.ops.object.mode_set(mode='EDIT')",
            "        bpy.ops.mesh.select_all(action='SELECT')",
            "        bpy.ops.transform.translate(value=tvec, orientation_type='GLOBAL')",
            "    elif op == 'set_origin':",
            "        bpy.ops.object.select_all(action='DESELECT')",
            "        obj.select_set(True)",
            "        bpy.context.view_layer.objects.active = obj",
            "        bpy.ops.object.origin_set(type=origin_type)",
            "    elif op == 'symmetrize_mesh':",
            "        bpy.ops.object.mode_set(mode='EDIT')",
            "        bpy.ops.mesh.select_all(action='SELECT')",
            "        axis_neg = sym_axis.startswith('NEGATIVE')",
            "        axis_idx = 0 if sym_axis.endswith('_X') else (1 if sym_axis.endswith('_Y') else 2)",
            "        tool = bpy.context.scene.tool_settings.mesh_symmetry",
            "        tool.use_x = axis_idx == 0",
            "        tool.use_y = axis_idx == 1",
            "        tool.use_z = axis_idx == 2",
            "        tool.neg_x = (axis_idx == 0) and axis_neg",
            "        tool.neg_y = (axis_idx == 1) and axis_neg",
            "        tool.neg_z = (axis_idx == 2) and axis_neg",
            "        bpy.ops.mesh.symmetrize(use=(True, True, True))",
            "finally:",
            "    bpy.ops.object.mode_set(mode=prev_mode if prev_mode in ('OBJECT', 'EDIT') else 'OBJECT')",
            "result = {",
            "    'object_name': obj.name,",
            "    'operation': op,",
            "    'changed': True,",
            "    'vertex_count': len(obj.data.vertices),",
            "    'face_count': len(obj.data.polygons),",
            "}",
            "print(json.dumps(result))",
            "",
        ]
    )


def build_object_transform_code(
    object_name: str,
    operation: str,
    location: tuple[float, float, float] | None = None,
    rotation: tuple[float, float, float] | None = None,
    scale: tuple[float, float, float] | None = None,
    apply_location: bool = False,
    apply_rotation: bool = False,
    apply_scale: bool = False,
) -> str:
    """Build Blender Python code for FR-Modeling-007 object-level transforms."""
    import math as _math

    return "\n".join(
        [
            "import json",
            "import math",
            "import bpy",
            f"obj_name = {json.dumps(object_name)}",
            f"op = {json.dumps(operation)}",
            f"loc = {json.dumps(list(location) if location is not None else None)}",
            f"rot = {json.dumps([_math.radians(r) for r in rotation] if rotation is not None else None)}",
            f"scl = {json.dumps(list(scale) if scale is not None else None)}",
            f"apply_loc = {bool(apply_location)}",
            f"apply_rot = {bool(apply_rotation)}",
            f"apply_scl = {bool(apply_scale)}",
            "obj = bpy.data.objects.get(obj_name)",
            "if obj is None:",
            f"    raise ValueError(f'Object not found: {object_name}')",
            "if op == 'set_object_transform':",
            "    if loc is not None:",
            "        obj.location = tuple(float(v) for v in loc)",
            "    if rot is not None:",
            "        obj.rotation_euler = tuple(float(v) for v in rot)",
            "    if scl is not None:",
            "        obj.scale = tuple(float(v) for v in scl)",
            "elif op == 'apply_transform':",
            "    bpy.context.view_layer.objects.active = obj",
            "    bpy.ops.object.select_all(action='DESELECT')",
            "    obj.select_set(True)",
            "    bpy.ops.object.transform_apply(location=apply_loc, rotation=apply_rot, scale=apply_scl)",
            "else:",
            "    raise ValueError(f'Unsupported object transform operation: ' + op)",
            "result = {",
            "    'object_name': obj.name,",
            "    'operation': op,",
            "    'changed': True,",
            "    'vertex_count': len(obj.data.vertices) if obj.type == 'MESH' else None,",
            "    'face_count': len(obj.data.polygons) if obj.type == 'MESH' else None,",
            "}",
            "print(json.dumps(result))",
            "",
        ]
    )


def build_modifier_code(
    object_name: str,
    action: str,
    modifier_name: str,
    modifier_type: str,
    parameters: dict[str, object],
) -> str:
    """Build Blender Python code for FR-Modeling-008 modifier lifecycle."""
    return "\n".join(
        [
            "import json",
            "import bpy",
            f"obj_name = {json.dumps(object_name)}",
            f"action = {json.dumps(action)}",
            f"mod_name = {json.dumps(modifier_name)}",
            f"mod_type = {json.dumps(modifier_type)}",
            f"params = {json.dumps(parameters, default=str)}",
            "obj = bpy.data.objects.get(obj_name)",
            "if obj is None:",
            f"    raise ValueError(f'Object not found: {object_name}')",
            "if obj.type != 'MESH':",
            f"    raise ValueError(f'Object is not a MESH: {object_name}')",
            "type_map = {",
            "    'SUBSURF': 'SUBSURF',",
            "    'BEVEL': 'BEVEL',",
            "    'BOOLEAN': 'BOOLEAN',",
            "    'ARRAY': 'ARRAY',",
            "    'MIRROR': 'MIRROR',",
            "    'SOLIDIFY': 'SOLIDIFY',",
            "    'DECIMATE': 'DECIMATE',",
            "    'REMESH': 'REMESH',",
            "    'WEIGHTED_NORMAL': 'WEIGHTED_NORMAL',",
            "}",
            "btype = type_map[mod_type]",
            "if action == 'add':",
            "    if not mod_name:",
            "        mod_name = btype",
            "    existing = obj.modifiers.get(mod_name)",
            "    if existing is not None:",
            "        obj.modifiers.remove(existing)",
            "    mod = obj.modifiers.new(name=mod_name, type=btype)",
            "    for key, value in params.items():",
            "        if hasattr(mod, key):",
            "            setattr(mod, key, value)",
            "elif action == 'configure':",
            "    if not mod_name:",
            "        mod_name = btype",
            "    mod = obj.modifiers.get(mod_name)",
            "    if mod is None:",
            "        raise ValueError(f'Modifier not found: ' + mod_name)",
            "    for key, value in params.items():",
            "        if hasattr(mod, key):",
            "            setattr(mod, key, value)",
            "elif action == 'apply':",
            "    if not mod_name:",
            "        mod_name = btype",
            "    if obj.modifiers.get(mod_name) is None:",
            "        raise ValueError(f'Modifier not found: ' + mod_name)",
            "    bpy.context.view_layer.objects.active = obj",
            "    bpy.ops.object.select_all(action='DESELECT')",
            "    obj.select_set(True)",
            "    bpy.ops.object.modifier_apply(modifier=mod_name)",
            "elif action == 'remove':",
            "    if not mod_name:",
            "        mod_name = btype",
            "    mod = obj.modifiers.get(mod_name)",
            "    if mod is not None:",
            "        obj.modifiers.remove(mod)",
            "else:",
            "    raise ValueError(f'Unsupported modifier action: ' + action)",
            "result = {",
            "    'object_name': obj.name,",
            "    'operation': action,",
            "    'changed': True,",
            "    'vertex_count': len(obj.data.vertices),",
            "    'face_count': len(obj.data.polygons),",
            "}",
            "print(json.dumps(result))",
            "",
        ]
    )


def build_uv_layout_code(
    object_name: str,
    method: str,
    uv_layer_name: str,
    angle_limit: float,
    island_margin: float,
) -> str:
    """Build Blender Python code for FR-Modeling-009 UV layout operations."""
    return "\n".join(
        [
            "import json",
            "import math",
            "import bpy",
            f"obj_name = {json.dumps(object_name)}",
            f"method = {json.dumps(method)}",
            f"uv_layer_name = {json.dumps(uv_layer_name)}",
            f"angle_limit = {angle_limit}",
            f"island_margin = {island_margin}",
            "obj = bpy.data.objects.get(obj_name)",
            "if obj is None:",
            f"    raise ValueError(f'Object not found: {object_name}')",
            "if obj.type != 'MESH':",
            f"    raise ValueError(f'Object is not a MESH: {object_name}')",
            "mesh = obj.data",
            "if not mesh.uv_layers:",
            "    mesh.uv_layers.new(name=uv_layer_name)",
            "layer = mesh.uv_layers.get(uv_layer_name)",
            "if layer is None:",
            "    layer = mesh.uv_layers.new(name=uv_layer_name)",
            "mesh.uv_layers.active = layer",
            "bpy.context.view_layer.objects.active = obj",
            "bpy.ops.object.select_all(action='DESELECT')",
            "obj.select_set(True)",
            "prev_mode = obj.mode",
            "try:",
            "    bpy.ops.object.mode_set(mode='EDIT')",
            "    bpy.ops.mesh.select_all(action='SELECT')",
            "    if method == 'UNWRAP':",
            "        bpy.ops.uv.unwrap(method='ANGLE_BASED')",
            "    elif method == 'SMART_PROJECT':",
            "        bpy.ops.uv.smart_project(angle_limit=math.radians(angle_limit), island_margin=island_margin)",
            "    elif method == 'CUBE_PROJECT':",
            "        bpy.ops.uv.cube_project(cube_size=1.0)",
            "    elif method in ('PACK_ISLANDS', 'CREATE_LAYER'):",
            "        bpy.ops.uv.pack_islands(margin=island_margin)",
            "    else:",
            "        raise ValueError(f'Unsupported UV method: ' + method)",
            "finally:",
            "    bpy.ops.object.mode_set(mode=prev_mode if prev_mode in ('OBJECT', 'EDIT') else 'OBJECT')",
            "result = {",
            "    'object_name': obj.name,",
            "    'operation': method,",
            "    'changed': True,",
            "}",
            "print(json.dumps(result))",
            "",
        ]
    )


def build_vertex_attribute_code(
    object_name: str,
    operation: str,
    attribute_name: str,
    domain: str,
    data_type: str,
    indices: tuple[int, ...],
    weight: float,
) -> str:
    """Build Blender Python code for FR-Modeling-010 vertex attribute operations."""
    return "\n".join(
        [
            "import json",
            "import bpy",
            f"obj_name = {json.dumps(object_name)}",
            f"op = {json.dumps(operation)}",
            f"attr_name = {json.dumps(attribute_name)}",
            f"domain = {json.dumps(domain)}",
            f"data_type = {json.dumps(data_type)}",
            f"indices = {tuple(indices)!r}",
            f"weight = {weight}",
            "obj = bpy.data.objects.get(obj_name)",
            "if obj is None:",
            f"    raise ValueError(f'Object not found: {object_name}')",
            "if obj.type != 'MESH':",
            f"    raise ValueError(f'Object is not a MESH: {object_name}')",
            "mesh = obj.data",
            "if op == 'create_vertex_group':",
            "    vg = obj.vertex_groups.get(attr_name)",
            "    if vg is None:",
            "        vg = obj.vertex_groups.new(name=attr_name)",
            "    for idx in indices:",
            "        if idx < len(mesh.vertices):",
            "            vg.add([idx], weight, 'REPLACE')",
            "elif op == 'assign_vertex_weights':",
            "    vg = obj.vertex_groups.get(attr_name)",
            "    if vg is None:",
            "        vg = obj.vertex_groups.new(name=attr_name)",
            "    for idx in indices:",
            "        if idx >= len(mesh.vertices):",
            "            raise ValueError(f'Vertex index out of range: ' + str(idx))",
            "        vg.add([idx], weight, 'REPLACE')",
            "elif op == 'create_attribute':",
            "    attr = mesh.attributes.get(attr_name)",
            "    if attr is None:",
            "        attr = mesh.attributes.new(name=attr_name, type=data_type, domain=domain)",
            "else:",
            "    raise ValueError(f'Unsupported vertex attribute operation: ' + op)",
            "result = {",
            "    'object_name': obj.name,",
            "    'operation': op,",
            "    'changed': True,",
            "}",
            "print(json.dumps(result))",
            "",
        ]
    )
