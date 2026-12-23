"""Stateless validation and bounded Blender code builders for Geometry Nodes."""

from __future__ import annotations

import json
import math
import re
from collections.abc import Mapping
from typing import Any

from .taxonomy_geometry_nodes_constant import (
    MAX_INSPECT_LIMIT,
    MAX_NURBS_ORDER,
    MIN_CIRCLE_RESOLUTION,
    MIN_INSPECT_LIMIT,
    MIN_NURBS_ORDER,
    VALID_ATTRIBUTE_DOMAINS,
    VALID_BAKE_OPERATIONS,
    VALID_BOUNDARY_MODES,
    VALID_CURVE_CONVERSION_NODE_TYPES,
    VALID_CURVE_NODE_TYPES,
    VALID_FIELD_NODE_TYPES,
    VALID_GRAPH_NODE_TYPES,
    VALID_GREASE_PENCIL_NODE_TYPES,
    VALID_IMPORT_NODE_TYPES,
    VALID_INSTANCE_NODE_TYPES,
    VALID_MESH_BOOLEAN_MODES,
    VALID_MESH_CONVERSION_NODE_TYPES,
    VALID_MESH_NODE_TYPES,
    VALID_POINTS_NODE_TYPES,
    VALID_ROTATION_AXES,
    VALID_ROUTING_NODE_TYPES,
    VALID_SCENE_NODE_TYPES,
    VALID_SPLINE_TYPES,
    VALID_TRANSFORM_NODE_TYPES,
    VALID_UV_NODE_TYPES,
    VALID_VOLUME_NODE_TYPES,
    VALID_VOLUME_SAMPLING_MODES,
)
from .taxonomy_geometry_nodes_vo import (
    GeometryCurveConversionRequestVO,
    GeometryCurveRequestVO,
    GeometryFieldRequestVO,
    GeometryGraphRequestVO,
    GeometryGreasePencilRequestVO,
    GeometryImportRequestVO,
    GeometryInstanceRequestVO,
    GeometryMeshConversionRequestVO,
    GeometryMeshRequestVO,
    GeometryPointsRequestVO,
    GeometryRoutingRequestVO,
    GeometrySceneRequestVO,
    GeometryTransformRequestVO,
    GeometryUVRequestVO,
    GeometryVolumeRequestVO,
)

_ATTR_NAME_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_.:-]*$")


def _py_literal(value: Any) -> str:
    """Render ``value`` as a Python-safe literal for splicing into generated Blender code.

    Generated code is executed inside Blender's Python interpreter. Unlike ``json.dumps``,
    which emits ``null``/``true``/``false``, this recursively formats Python literals
    (``None``/``True``/``False``, ``json.dumps`` for strings, ``repr`` for numbers,
    and recursive lists/tuples/dicts) so every substituted token is valid Python syntax.
    """
    if value is None:
        return "None"
    if isinstance(value, bool):
        return "True" if value else "False"
    if isinstance(value, (int, float)):
        return repr(value)
    if isinstance(value, str):
        return json.dumps(value)
    if isinstance(value, (list, tuple)):
        return "[" + ", ".join(_py_literal(item) for item in value) + "]"
    if isinstance(value, Mapping):
        items = ", ".join(f"{_py_literal(str(k))}: {_py_literal(v)}" for k, v in value.items())
        return "{" + items + "}"
    raise TypeError(f"Unsupported literal type for generated code: {type(value).__name__}")


def _substitute_tokens(template: str, replacements: Mapping[str, str]) -> str:
    """Replace placeholder tokens in a single pass so substituted values never collide with later tokens."""
    pattern = re.compile("|".join(re.escape(token) for token in replacements))
    return pattern.sub(lambda match: replacements[match.group(0)], template)


def validate_finite_positive(value: float, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{label} must be a finite number")
    numeric = float(value)
    if not math.isfinite(numeric) or numeric <= 0.0:
        raise ValueError(f"{label} must be finite and > 0")
    return numeric


def validate_finite_non_negative(value: float, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{label} must be a finite number")
    numeric = float(value)
    if not math.isfinite(numeric) or numeric < 0.0:
        raise ValueError(f"{label} must be finite and >= 0")
    return numeric


def validate_finite_vector(
    values: tuple[float, float, float], label: str, *, positive: bool = False
) -> tuple[float, float, float]:
    if len(values) != 3:
        raise ValueError(f"{label} must have exactly 3 components")
    validated: list[float] = []
    for idx, item in enumerate(values):
        if isinstance(item, bool) or not isinstance(item, (int, float)):
            raise ValueError(f"{label}[{idx}] must be a finite number")
        numeric = float(item)
        if not math.isfinite(numeric):
            raise ValueError(f"{label}[{idx}] must be finite")
        if positive and numeric <= 0.0:
            raise ValueError(f"{label}[{idx}] must be > 0")
        validated.append(numeric)
    return (validated[0], validated[1], validated[2])


def validate_int_min(value: int, minimum: int, label: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise ValueError(f"{label} must be an integer >= {minimum}")
    return value


def validate_attribute_name(name: str | None, label: str = "attribute_name") -> str:
    if not isinstance(name, str) or not name or not _ATTR_NAME_RE.match(name):
        raise ValueError(f"{label} is empty or contains invalid characters")
    return name


def build_inspect_group_code(group_name: str, limit: int) -> str:
    """Build Blender code to inspect a Geometry Nodes group.

    Intentionally omits ``attribute_names``; FR-008 ``query_attribute_metadata`` is
    responsible for querying named attributes.
    """
    if isinstance(limit, bool) or not isinstance(limit, int) or not (MIN_INSPECT_LIMIT <= limit <= MAX_INSPECT_LIMIT):
        raise ValueError(f"limit must be an integer between {MIN_INSPECT_LIMIT} and {MAX_INSPECT_LIMIT}")
    replacements = {
        "__GROUP_NAME__": _py_literal(group_name),
        "__LIMIT__": _py_literal(limit),
    }
    return _substitute_tokens(
        """
import bpy
name = __GROUP_NAME__
limit = __LIMIT__
group = bpy.data.node_groups.get(name)
if group is None:
    raise ValueError(f'Geometry Nodes group not found: {name}')
links = []
for link in list(group.links)[:limit]:
    links.append({"from_node": link.from_node.name, "from_socket": link.from_socket.name,
                  "to_node": link.to_node.name, "to_socket": link.to_socket.name})
sockets = []
interface = getattr(group, "interface", None)
if interface is not None and hasattr(interface, "items_tree"):
    for item in list(interface.items_tree)[:limit]:
        if hasattr(item, "socket_type"):
            sockets.append({"name": item.name, "socket_type": item.socket_type,
                            "is_output": bool(getattr(item, "in_out", "INPUT") == "OUTPUT")})
result = {"name": group.name, "node_count": len(group.nodes), "links": links, "sockets": sockets}
""",
        replacements,
    )


def build_create_group_code(group_name: str, object_name: str | None) -> str:
    replacements = {
        "__GROUP_NAME__": _py_literal(group_name),
        "__OBJECT_NAME__": _py_literal(object_name),
    }
    return _substitute_tokens(
        """
import bpy
name = __GROUP_NAME__
group = bpy.data.node_groups.get(name)
created = group is None
if group is None:
    group = bpy.data.node_groups.new(name, "GeometryNodeTree")
    interface = getattr(group, "interface", None)
    if interface is not None:
        interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
        interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    input_node = group.nodes.new("NodeGroupInput")
    output_node = group.nodes.new("NodeGroupOutput")
    input_socket = input_node.outputs.get("Geometry")
    output_socket = output_node.inputs.get("Geometry")
    if input_socket is not None and output_socket is not None:
        group.links.new(input_socket, output_socket)
obj_name = __OBJECT_NAME__
modifier_name = None
if obj_name:
    obj = bpy.data.objects.get(obj_name)
    if obj is None:
        raise ValueError(f'Object not found: {obj_name}')
    modifier = next((item for item in obj.modifiers if item.type == "NODES"), None)
    if modifier is None:
        modifier = obj.modifiers.new(name="GeometryNodes", type="NODES")
    modifier.node_group = group
    modifier_name = modifier.name
result = {"group_name": group.name, "changed": created, "object_name": obj_name or None,
          "modifier_name": modifier_name, "message": "Geometry Nodes group ready"}
""",
        replacements,
    )


def build_set_link_code(group_name: str, from_node: str, from_socket: str, to_node: str, to_socket: str) -> str:
    code = """
import bpy
group = bpy.data.node_groups.get(__GROUP_NAME__)
if group is None:
    raise ValueError(f'Geometry Nodes group not found: {__GROUP_NAME__}')
source = group.nodes.get(__FROM_NODE__)
target = group.nodes.get(__TO_NODE__)
if source is None or target is None:
    raise ValueError("Geometry Nodes source or target node not found")
source_socket = source.outputs.get(__FROM_SOCKET__)
target_socket = target.inputs.get(__TO_SOCKET__)
if source_socket is None or target_socket is None:
    raise ValueError("Geometry Nodes source or target socket not found")
for link in group.links:
    if link.from_socket == source_socket and link.to_socket == target_socket:
        result = {"group_name": group.name, "changed": False, "message": "Link already exists"}
        break
else:
    group.links.new(source_socket, target_socket)
    result = {"group_name": group.name, "changed": True, "message": "Link created"}
"""
    replacements = {
        "__GROUP_NAME__": _py_literal(group_name),
        "__FROM_NODE__": _py_literal(from_node),
        "__FROM_SOCKET__": _py_literal(from_socket),
        "__TO_NODE__": _py_literal(to_node),
        "__TO_SOCKET__": _py_literal(to_socket),
    }
    return _substitute_tokens(code, replacements)


def build_bind_modifier_code(object_name: str, group_name: str, enabled: bool | None) -> str:
    replacements = {
        "__OBJECT_NAME__": _py_literal(object_name),
        "__GROUP_NAME__": _py_literal(group_name),
        "__ENABLED__": _py_literal(enabled),
    }
    return _substitute_tokens(
        """
import bpy
obj = bpy.data.objects.get(__OBJECT_NAME__)
if obj is None:
    raise ValueError(f'Object not found: {__OBJECT_NAME__}')
group = bpy.data.node_groups.get(__GROUP_NAME__)
if group is None:
    raise ValueError(f'Geometry Nodes group not found: {__GROUP_NAME__}')
modifier = next((item for item in obj.modifiers if item.type == "NODES"), None)
created = modifier is None
if modifier is None:
    modifier = obj.modifiers.new(name="GeometryNodes", type="NODES")
changed = created or modifier.node_group != group
modifier.node_group = group
enabled_val = __ENABLED__
if enabled_val is not None and modifier.show_viewport != bool(enabled_val):
    modifier.show_viewport = bool(enabled_val)
    changed = True
result = {"group_name": group.name, "changed": changed, "object_name": obj.name,
          "modifier_name": modifier.name, "message": "Modifier bound"}
""",
        replacements,
    )


def build_bake_modifier_code(request: GeometryGraphRequestVO) -> str:
    if not request.object_name:
        raise ValueError("object_name is required for bake_modifier")
    if request.bake_operation not in VALID_BAKE_OPERATIONS:
        raise ValueError(f"Unsupported bake operation: {request.bake_operation}")
    validate_int_min(request.bake_index, 0, "bake_index")
    bake_op_literal = _py_literal(request.bake_operation)
    replacements = {
        "__OBJECT_NAME__": _py_literal(request.object_name),
        "__MODIFIER_NAME__": _py_literal(request.modifier_name),
        "__BAKE_INDEX__": _py_literal(request.bake_index),
        "__BAKE_OP__": bake_op_literal,
        "__GROUP_NAME__": _py_literal(request.group_name),
    }
    return _substitute_tokens(
        """
import bpy
obj = bpy.data.objects.get(__OBJECT_NAME__)
if obj is None:
    raise ValueError(f'Object not found: {__OBJECT_NAME__}')
mod_name = __MODIFIER_NAME__
modifier = obj.modifiers.get(mod_name) if mod_name else next((m for m in obj.modifiers if m.type == "NODES"), None)
if modifier is None:
    raise ValueError("Nodes modifier not found")
bakes = getattr(modifier, "bakes", [])
idx = __BAKE_INDEX__
if idx < 0 or idx >= len(bakes):
    raise ValueError(f'Bake index out of range: {idx}')
bake_op = __BAKE_OP__
op_name = "geometry_node_bake_" + bake_op
op = getattr(bpy.ops.object, op_name, None)
warnings = []
if callable(op):
    op(session_uid=modifier.bakes[idx].bake_id)
    changed = True
    message = f"Bake operation {bake_op} completed"
else:
    changed = False
    warnings.append(f"Bake operator {op_name} is unavailable in this Blender runtime")
    message = f"Bake operation {bake_op} skipped: operator unavailable"
result = {"group_name": __GROUP_NAME__, "changed": changed, "object_name": obj.name,
          "modifier_name": modifier.name, "message": message, "warnings": warnings}
""",
        replacements,
    )


def build_instantiate_node_group_code(request: GeometryGraphRequestVO) -> str:
    if request.node_type not in VALID_GRAPH_NODE_TYPES:
        raise ValueError(f"Unsupported graph node type: {request.node_type}")
    replacements = {
        "__GROUP_NAME__": _py_literal(request.group_name),
        "__TARGET_GROUP_NAME__": _py_literal(request.target_group_name),
        "__NODE_NAME__": _py_literal(request.node_name),
        "__NODE_TYPE__": _py_literal(request.node_type),
    }
    return _substitute_tokens(
        """
import bpy
group = bpy.data.node_groups.get(__GROUP_NAME__)
if group is None:
    raise ValueError(f'Geometry Nodes group not found: {__GROUP_NAME__}')
target_name = __TARGET_GROUP_NAME__
target_group = None
if target_name:
    target_group = bpy.data.node_groups.get(target_name)
    if target_group is None:
        raise ValueError(f'Target Geometry Nodes group not found: {target_name}')
node_name = __NODE_NAME__ or __NODE_TYPE__
node = group.nodes.get(node_name)
created = node is None
if node is None:
    node = group.nodes.new(__NODE_TYPE__)
    node.name = node_name
changed = created
if target_group is not None and hasattr(node, "node_tree") and node.node_tree != target_group:
    node.node_tree = target_group
    changed = True
result = {"group_name": group.name, "changed": changed,
          "message": f"Graph node ready: {node.name}"}
""",
        replacements,
    )


def build_mesh_node_code(request: GeometryMeshRequestVO) -> str:
    if request.node_type not in VALID_MESH_NODE_TYPES:
        raise ValueError(f"Unsupported mesh node type: {request.node_type}")
    if request.dimensions is not None:
        validate_finite_vector(request.dimensions, "dimensions", positive=True)
    if request.radius is not None:
        validate_finite_positive(request.radius, "radius")
    if request.vertices is not None:
        validate_int_min(request.vertices, 3, "vertices")
    if request.segments is not None:
        validate_int_min(request.segments, 3, "segments")
    if request.rings is not None:
        validate_int_min(request.rings, 2, "rings")
    if request.cuts is not None:
        validate_int_min(request.cuts, 1, "cuts")
    if request.merge_distance is not None:
        validate_finite_non_negative(request.merge_distance, "merge_distance")
    if request.boolean_mode is not None and request.boolean_mode not in VALID_MESH_BOOLEAN_MODES:
        raise ValueError(f"Unsupported MeshBoolean mode: {request.boolean_mode}")
    if request.bevel_offset is not None:
        validate_finite_non_negative(request.bevel_offset, "bevel_offset")
    if request.extrude_offset is not None:
        validate_finite_non_negative(request.extrude_offset, "extrude_offset")

    params = {
        "dimensions": list(request.dimensions) if request.dimensions is not None else None,
        "radius": request.radius,
        "vertices": request.vertices,
        "segments": request.segments,
        "rings": request.rings,
        "cuts": request.cuts,
        "merge_distance": request.merge_distance,
        "boolean_mode": request.boolean_mode,
        "bevel_offset": request.bevel_offset,
        "extrude_offset": request.extrude_offset,
    }
    return _build_generic_node_code(request.group_name, request.node_type, request.node_name, params, "Mesh")


def build_mesh_conversion_code(request: GeometryMeshConversionRequestVO) -> str:
    if request.node_type not in VALID_MESH_CONVERSION_NODE_TYPES:
        raise ValueError(f"Unsupported mesh conversion node type: {request.node_type}")
    if request.resolution is not None:
        validate_int_min(request.resolution, 1, "resolution")
    if request.sampling_mode is not None and request.sampling_mode not in VALID_VOLUME_SAMPLING_MODES:
        raise ValueError(f"Unsupported sampling_mode: {request.sampling_mode}")
    if request.boundary_mode is not None and request.boundary_mode not in VALID_BOUNDARY_MODES:
        raise ValueError(f"Unsupported boundary_mode: {request.boundary_mode}")
    params = {
        "resolution": request.resolution,
        "sampling_mode": request.sampling_mode,
        "boundary_mode": request.boundary_mode,
        "selection_mode": request.selection_mode,
    }
    return _build_generic_node_code(request.group_name, request.node_type, request.node_name, params, "MeshConversion")


def build_curve_node_code(request: GeometryCurveRequestVO) -> str:
    if request.node_type not in VALID_CURVE_NODE_TYPES:
        raise ValueError(f"Unsupported curve node type: {request.node_type}")
    if request.radius is not None:
        validate_finite_positive(request.radius, "radius")
    if request.resolution is not None:
        min_res = MIN_CIRCLE_RESOLUTION if request.node_type == "GeometryNodeCurvePrimitiveCircle" else 1
        validate_int_min(request.resolution, min_res, "resolution")
    if request.spline_type is not None and request.spline_type not in VALID_SPLINE_TYPES:
        raise ValueError(f"Unsupported spline_type: {request.spline_type}")
    if request.nurbs_order is not None and (
        isinstance(request.nurbs_order, bool)
        or not isinstance(request.nurbs_order, int)
        or not (MIN_NURBS_ORDER <= request.nurbs_order <= MAX_NURBS_ORDER)
    ):
        raise ValueError(f"nurbs_order must be an integer between {MIN_NURBS_ORDER} and {MAX_NURBS_ORDER}")
    if request.nurbs_weight is not None:
        validate_finite_positive(request.nurbs_weight, "nurbs_weight")
    params = {
        "radius": request.radius,
        "resolution": request.resolution,
        "spline_type": request.spline_type,
        "nurbs_order": request.nurbs_order,
        "nurbs_weight": request.nurbs_weight,
        "cyclic": request.cyclic,
        "attribute_name": request.attribute_name,
        "text": request.text,
    }
    return _build_generic_node_code(request.group_name, request.node_type, request.node_name, params, "Curve")


def build_curve_conversion_code(request: GeometryCurveConversionRequestVO) -> str:
    if request.node_type not in VALID_CURVE_CONVERSION_NODE_TYPES:
        raise ValueError(f"Unsupported curve conversion node type: {request.node_type}")
    if request.node_type == "GeometryNodeCurveToMesh" and request.profile_point_count is not None:
        validate_int_min(request.profile_point_count, 1, "profile_point_count")
    params = {
        "profile_point_count": request.profile_point_count,
        "profile_node": request.profile_node,
        "grease_pencil_object": request.grease_pencil_object,
        "layer_name": request.layer_name,
        "fill_open_curve": request.fill_open_curve,
    }
    return _build_generic_node_code(request.group_name, request.node_type, request.node_name, params, "CurveConversion")


def build_points_node_code(request: GeometryPointsRequestVO) -> str:
    if request.node_type not in VALID_POINTS_NODE_TYPES:
        raise ValueError(f"Unsupported points node type: {request.node_type}")
    if request.count is not None:
        validate_int_min(request.count, 1, "count")
    if request.density is not None:
        validate_finite_non_negative(request.density, "density")
    if request.radius is not None:
        validate_finite_positive(request.radius, "radius")
    if request.grid_dimensions is not None:
        if len(request.grid_dimensions) != 3:
            raise ValueError("grid_dimensions must have 3 axes")
        for idx, axis in enumerate(request.grid_dimensions):
            validate_int_min(axis, 1, f"grid_dimensions[{idx}]")
    params = {
        "count": request.count,
        "density": request.density,
        "seed": request.seed,
        "radius": request.radius,
        "grid_dimensions": list(request.grid_dimensions) if request.grid_dimensions is not None else None,
        "source_geometry": request.source_geometry,
    }
    return _build_generic_node_code(request.group_name, request.node_type, request.node_name, params, "Points")


def build_transform_node_code(request: GeometryTransformRequestVO) -> str:
    if request.node_type not in VALID_TRANSFORM_NODE_TYPES:
        raise ValueError(f"Unsupported transform node type: {request.node_type}")
    if request.translation is not None:
        validate_finite_vector(request.translation, "translation", positive=False)
    if request.rotation is not None:
        validate_finite_vector(request.rotation, "rotation", positive=False)
    if request.scale is not None:
        validate_finite_vector(request.scale, "scale", positive=False)
    if request.distance_bound is not None and request.distance_bound < 0:
        raise ValueError("distance_bound must be >= 0")
    params = {
        "translation": list(request.translation) if request.translation is not None else None,
        "rotation": list(request.rotation) if request.rotation is not None else None,
        "scale": list(request.scale) if request.scale is not None else None,
        "distance_bound": request.distance_bound,
        "selection_mode": request.selection_mode,
    }
    return _build_generic_node_code(request.group_name, request.node_type, request.node_name, params, "Transform")


def build_instance_node_code(request: GeometryInstanceRequestVO) -> str:
    if request.node_type not in VALID_INSTANCE_NODE_TYPES:
        raise ValueError(f"Unsupported instance node type: {request.node_type}")
    if request.translation is not None:
        validate_finite_vector(request.translation, "translation")
    if request.rotation is not None:
        validate_finite_vector(request.rotation, "rotation")
    if request.scale is not None:
        validate_finite_vector(request.scale, "scale")
    if request.rotation_axis is not None and request.rotation_axis not in VALID_ROTATION_AXES:
        raise ValueError(f"Unsupported rotation_axis: {request.rotation_axis}")
    if request.rotation_angle is not None and (
        isinstance(request.rotation_angle, bool)
        or not isinstance(request.rotation_angle, (int, float))
        or not math.isfinite(float(request.rotation_angle))
    ):
        raise ValueError("rotation_angle must be finite")
    if request.cluster_threshold is not None:
        validate_finite_positive(request.cluster_threshold, "cluster_threshold")
    params = {
        "translation": list(request.translation) if request.translation is not None else None,
        "rotation": list(request.rotation) if request.rotation is not None else None,
        "scale": list(request.scale) if request.scale is not None else None,
        "rotation_axis": request.rotation_axis,
        "rotation_angle": request.rotation_angle,
        "cluster_threshold": request.cluster_threshold,
    }
    return _build_generic_node_code(request.group_name, request.node_type, request.node_name, params, "Instance")


def build_field_node_code(request: GeometryFieldRequestVO) -> str:
    if request.node_type not in VALID_FIELD_NODE_TYPES:
        raise ValueError(f"Unsupported field node type: {request.node_type}")
    if request.domain is not None and request.domain not in VALID_ATTRIBUTE_DOMAINS:
        raise ValueError(f"Unsupported attribute domain: {request.domain}")
    if request.blur_radius is not None:
        validate_finite_non_negative(request.blur_radius, "blur_radius")
    if request.attribute_name is not None or request.node_type in {
        "GeometryNodeStoreNamedAttribute",
        "GeometryNodeRemoveAttribute",
        "GeometryNodeRenameAttribute",
    }:
        validate_attribute_name(request.attribute_name, "attribute_name")
    if request.new_attribute_name is not None:
        validate_attribute_name(request.new_attribute_name, "new_attribute_name")
    params = {
        "attribute_name": request.attribute_name,
        "new_attribute_name": request.new_attribute_name,
        "domain": request.domain,
        "interpolation_mode": request.interpolation_mode,
        "blur_radius": request.blur_radius,
        "source_geometry": request.source_geometry,
    }
    return _build_generic_node_code(request.group_name, request.node_type, request.node_name, params, "Field")


def build_field_metadata_code(request: GeometryFieldRequestVO) -> str:
    if request.domain is not None and request.domain not in VALID_ATTRIBUTE_DOMAINS:
        raise ValueError(f"Unsupported attribute domain: {request.domain}")
    replacements = {
        "__GROUP_NAME__": _py_literal(request.group_name),
    }
    return _substitute_tokens(
        """
import bpy
group = bpy.data.node_groups.get(__GROUP_NAME__)
if group is None:
    raise ValueError(f'Geometry Nodes group not found: {__GROUP_NAME__}')
attr_names = [getattr(node, "attribute_name", "") for node in group.nodes if hasattr(node, "attribute_name") and getattr(node, "attribute_name", "")]
result = {"name": group.name, "node_count": len(group.nodes), "links": [], "sockets": [], "attribute_names": attr_names}
""",
        replacements,
    )


def build_uv_node_code(request: GeometryUVRequestVO) -> str:
    if request.node_type not in VALID_UV_NODE_TYPES:
        raise ValueError(f"Unsupported UV node type: {request.node_type}")
    if request.margin is not None:
        validate_finite_non_negative(request.margin, "margin")
    if request.scale_factor is not None:
        validate_finite_positive(request.scale_factor, "scale_factor")
    if request.material_name is not None and not isinstance(request.material_name, str):
        raise ValueError("material_name must be a string")
    params = {
        "material_name": request.material_name,
        "margin": request.margin,
        "scale_factor": request.scale_factor,
    }
    return _build_generic_node_code(request.group_name, request.node_type, request.node_name, params, "UV")


def build_volume_node_code(request: GeometryVolumeRequestVO) -> str:
    if request.node_type not in VALID_VOLUME_NODE_TYPES:
        raise ValueError(f"Unsupported volume node type: {request.node_type}")
    if request.dimensions is not None:
        validate_finite_vector(request.dimensions, "dimensions", positive=True)
    if request.resolution is not None:
        if len(request.resolution) != 3:
            raise ValueError("resolution must have 3 axes")
        for idx, axis in enumerate(request.resolution):
            validate_int_min(axis, 1, f"resolution[{idx}]")
    if request.iterations is not None:
        validate_int_min(request.iterations, 1, "iterations")
    if request.velocity_scale is not None:
        validate_finite_positive(request.velocity_scale, "velocity_scale")
    if request.fillet_radius is not None:
        validate_finite_non_negative(request.fillet_radius, "fillet_radius")
    if request.offset_value is not None:
        if isinstance(request.offset_value, bool) or not isinstance(request.offset_value, (int, float)):
            raise ValueError("offset_value must be a finite number")
        if not math.isfinite(float(request.offset_value)):
            raise ValueError("offset_value must be finite")
    params = {
        "dimensions": list(request.dimensions) if request.dimensions is not None else None,
        "resolution": list(request.resolution) if request.resolution is not None else None,
        "iterations": request.iterations,
        "velocity_scale": request.velocity_scale,
        "fillet_radius": request.fillet_radius,
        "offset_value": request.offset_value,
    }
    return _build_generic_node_code(request.group_name, request.node_type, request.node_name, params, "Volume")


def build_import_node_code(request: GeometryImportRequestVO) -> str:
    if request.node_type not in VALID_IMPORT_NODE_TYPES:
        raise ValueError(f"Unsupported import node type: {request.node_type}")
    expected_extension = {
        "GeometryNodeImportOBJ": ".obj",
        "GeometryNodeImportSTL": ".stl",
        "GeometryNodeImportPLY": ".ply",
        "GeometryNodeImportCSV": ".csv",
        "GeometryNodeImportVDB": ".vdb",
        "GeometryNodeImportSPZ": ".spz",
        "GeometryNodeImportText": ".txt",
    }.get(request.node_type)
    if request.file_path is not None:
        path = request.file_path.strip()
        if not path:
            raise ValueError("file_path must not be empty")
        if expected_extension is not None and not path.lower().endswith(expected_extension):
            raise ValueError(
                f"Unsupported import format extension for {request.node_type}: expected {expected_extension}"
            )
    if request.csv_columns is not None and not request.csv_columns:
        raise ValueError("csv_columns must not be empty when provided")
    if request.font_size is not None:
        validate_finite_positive(request.font_size, "font_size")
    if request.sound_name is not None and not isinstance(request.sound_name, str):
        raise ValueError("sound_name must be a string")
    params = {
        "file_path": request.file_path,
        "csv_columns": tuple(request.csv_columns) if request.csv_columns else None,
        "font_size": request.font_size,
        "sound_name": request.sound_name,
    }
    return _build_generic_node_code(request.group_name, request.node_type, request.node_name, params, "Import")


def build_scene_node_code(request: GeometrySceneRequestVO) -> str:
    if request.node_type not in VALID_SCENE_NODE_TYPES:
        raise ValueError(f"Unsupported scene node type: {request.node_type}")
    params = {
        "object_name": request.object_name,
        "camera_name": request.camera_name,
        "collection_name": request.collection_name,
        "bone_name": request.bone_name,
    }
    return _build_generic_node_code(request.group_name, request.node_type, request.node_name, params, "Scene")


def build_grease_pencil_node_code(request: GeometryGreasePencilRequestVO) -> str:
    if request.node_type not in VALID_GREASE_PENCIL_NODE_TYPES:
        raise ValueError(f"Unsupported grease pencil node type: {request.node_type}")
    if request.color is not None:
        validate_finite_vector(request.color, "color", positive=True)
        for idx, channel in enumerate(request.color):
            if channel > 1.0:
                raise ValueError(f"color[{idx}] must be between 0.0 and 1.0")
    if request.opacity is not None:
        validate_finite_non_negative(request.opacity, "opacity")
    if request.depth is not None:
        validate_finite_positive(request.depth, "depth")
    if request.softness is not None:
        validate_finite_non_negative(request.softness, "softness")
    if request.layer_name is not None and not isinstance(request.layer_name, str):
        raise ValueError("layer_name must be a string")
    params = {
        "layer_name": request.layer_name,
        "color": list(request.color) if request.color is not None else None,
        "opacity": request.opacity,
        "depth": request.depth,
        "softness": request.softness,
    }
    return _build_generic_node_code(request.group_name, request.node_type, request.node_name, params, "GreasePencil")


def build_routing_node_code(request: GeometryRoutingRequestVO) -> str:
    if request.node_type not in VALID_ROUTING_NODE_TYPES:
        raise ValueError(f"Unsupported routing node type: {request.node_type}")
    if request.index is not None:
        validate_int_min(request.index, 0, "index")
    if request.menu_selection is not None and not isinstance(request.menu_selection, str):
        raise ValueError("menu_selection must be a string")
    if request.tag_value is not None and not isinstance(request.tag_value, str):
        raise ValueError("tag_value must be a string")
    if request.list_length is not None:
        validate_int_min(request.list_length, 0, "list_length")
    params = {
        "index": request.index,
        "menu_selection": request.menu_selection,
        "tag_value": request.tag_value,
        "list_length": request.list_length,
    }
    return _build_generic_node_code(request.group_name, request.node_type, request.node_name, params, "Routing")


def _build_generic_node_code(
    group_name: str,
    node_type: str,
    node_name: str | None,
    params: Mapping[str, Any],
    subsystem: str,
) -> str:
    # Serialize params with _py_literal so every None becomes Python `None` — never the
    # JSON token `null`, which would raise NameError in the generated source.
    params_literal = _py_literal(dict(params))
    subsystem_literal = _py_literal(subsystem)
    replacements = {
        "__GROUP_NAME__": _py_literal(group_name),
        "__NODE_TYPE__": _py_literal(node_type),
        "__NODE_NAME__": _py_literal(node_name),
        "__PARAMS__": params_literal,
        "__SUBSYSTEM__": subsystem_literal,
    }
    return _substitute_tokens(
        """
import bpy
group = bpy.data.node_groups.get(__GROUP_NAME__)
if group is None:
    raise ValueError(f'Geometry Nodes group not found: {__GROUP_NAME__}')
target_name = __NODE_NAME__ or __NODE_TYPE__
node = group.nodes.get(target_name)
created = node is None
if node is None:
    node = group.nodes.new(__NODE_TYPE__)
    node.name = target_name
params = __PARAMS__
changed = created
skipped = []
for key, value in params.items():
    if value is None:
        continue
    if hasattr(node, key):
        setattr(node, key, value)
        changed = True
    elif key in node.inputs:
        node.inputs[key].default_value = value
        changed = True
    else:
        skipped.append(key)
subsystem = __SUBSYSTEM__
warnings = []
for _sk in skipped:
    warnings.append(f"Parameter {_sk!r} not found on {node.bl_idname}; skipped")
result = {"group_name": group.name, "changed": changed,
          "message": f"{subsystem} node ready: {node.name}", "warnings": warnings}
""",
        replacements,
    )
