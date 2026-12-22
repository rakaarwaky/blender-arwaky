"""Stateless validation helpers for modeling requests.

Utility layer: pure functions, depends only on taxonomy and stdlib.
"""

from __future__ import annotations

import math

from .taxonomy_modeling_constant import (
    ALLOWED_ATTRIBUTE_DATA_TYPES,
    ALLOWED_ATTRIBUTE_DOMAINS,
    ALLOWED_CLEANUP_OPERATIONS,
    ALLOWED_MESH_TRANSFORM_OPERATIONS,
    ALLOWED_MODIFIER_ACTIONS,
    ALLOWED_MODIFIER_TYPES,
    ALLOWED_NORMALS_OPERATIONS,
    ALLOWED_ORIGIN_TYPES,
    ALLOWED_PRIMITIVE_TYPES,
    ALLOWED_SYMMETRIZE_AXES,
    ALLOWED_TOPOLOGY_OPERATIONS,
    ALLOWED_UV_METHODS,
    MAX_ARRAY_COUNT,
    MAX_ATTRIBUTE_NAME_LENGTH,
    MAX_AUTO_SMOOTH_ANGLE,
    MAX_BEVEL_OFFSET,
    MAX_CLEANUP_SIDES,
    MAX_INSPECTION_LIMIT,
    MAX_MERGE_DISTANCE,
    MAX_PRIMITIVE_SEGMENTS,
    MAX_PRIMITIVE_SIZE,
    MAX_SELECTION_INDICES,
    MAX_SOLIDIFY_THICKNESS,
    MAX_SUBSURF_LEVELS,
    MAX_TOPOLOGY_CUTS,
    MAX_TOPOLOGY_SEGMENTS,
    MAX_UV_ANGLE_LIMIT,
    MAX_UV_ISLAND_MARGIN,
    MAX_UV_LAYER_NAME_LENGTH,
    MAX_VERTEX_WEIGHT,
    MIN_ARRAY_COUNT,
    MIN_AUTO_SMOOTH_ANGLE,
    MIN_BEVEL_OFFSET,
    MIN_CLEANUP_SIDES,
    MIN_INSPECTION_LIMIT,
    MIN_MERGE_DISTANCE,
    MIN_PRIMITIVE_SEGMENTS,
    MIN_PRIMITIVE_SIZE,
    MIN_SOLIDIFY_THICKNESS,
    MIN_SUBSURF_LEVELS,
    MIN_TOPOLOGY_CUTS,
    MIN_TOPOLOGY_SEGMENTS,
    MIN_UV_ANGLE_LIMIT,
    MIN_UV_ISLAND_MARGIN,
    MIN_VERTEX_WEIGHT,
)
from .taxonomy_modeling_vo import (
    MeshCleanupRequestVO,
    MeshNormalsRequestVO,
    MeshTransformRequestVO,
    ModifierRequestVO,
    ObjectTransformRequestVO,
    PrimitiveCreationRequestVO,
    TopologyEditRequestVO,
    UvLayoutRequestVO,
    VertexAttributeRequestVO,
)


def validate_object_name(object_name: object) -> str:
    """Validate that an object name is a non-empty string."""
    if not isinstance(object_name, str):
        raise ValueError("object_name must be a string")
    name = object_name.strip()
    if not name:
        raise ValueError("object_name must not be empty")
    return name


def validate_inspection_limit(limit: int) -> int:
    """Validate mesh inspection limit is within 1..1000."""
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise ValueError(f"limit must be an integer, got {type(limit).__name__}")
    if not MIN_INSPECTION_LIMIT <= limit <= MAX_INSPECTION_LIMIT:
        raise ValueError(f"limit must be between {MIN_INSPECTION_LIMIT} and {MAX_INSPECTION_LIMIT}, got {limit}")
    return limit


def validate_finite_vector3(
    vector: tuple[float, float, float],
    label: str = "vector",
    allow_zero: bool = True,
) -> tuple[float, float, float]:
    """Validate a 3-element numeric vector contains only finite floats."""
    if len(vector) != 3:
        raise ValueError(f"{label} must have exactly 3 components")
    result: list[float] = []
    for index, value in enumerate(vector):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"{label}[{index}] must be numeric")
        fval = float(value)
        if not math.isfinite(fval):
            raise ValueError(f"{label}[{index}] must be finite")
        result.append(fval)
    if not allow_zero and all(v == 0.0 for v in result):
        raise ValueError(f"{label} must not be a zero vector")
    return (result[0], result[1], result[2])


def validate_primitive_request(
    request: PrimitiveCreationRequestVO,
) -> tuple[str, float, int, tuple[float, float, float]]:
    """Validate FR-Modeling-002 primitive creation parameters."""
    primitive_type = str(request.primitive_type).strip().upper()
    if primitive_type not in ALLOWED_PRIMITIVE_TYPES:
        raise ValueError(f"Unsupported primitive_type: {request.primitive_type}")

    if isinstance(request.size, bool) or not isinstance(request.size, (int, float)):
        raise ValueError("size must be numeric")
    size = float(request.size)
    if not math.isfinite(size) or not MIN_PRIMITIVE_SIZE <= size <= MAX_PRIMITIVE_SIZE:
        raise ValueError(f"size must be between {MIN_PRIMITIVE_SIZE} and {MAX_PRIMITIVE_SIZE}, got {request.size}")

    if isinstance(request.segments, bool) or not isinstance(request.segments, int):
        raise ValueError("segments must be an integer")
    segments = request.segments
    if not MIN_PRIMITIVE_SEGMENTS <= segments <= MAX_PRIMITIVE_SEGMENTS:
        raise ValueError(
            f"segments must be between {MIN_PRIMITIVE_SEGMENTS} and {MAX_PRIMITIVE_SEGMENTS}, got {segments}"
        )

    location = validate_finite_vector3(request.location, label="location", allow_zero=True)
    return primitive_type, size, segments, location


def validate_topology_request(
    request: TopologyEditRequestVO,
) -> tuple[str, str, tuple[int, ...], float, int, int]:
    """Validate FR-Modeling-003 topology edit parameters."""
    object_name = validate_object_name(request.object_name)
    operation = str(request.operation).strip().lower()
    if operation not in ALLOWED_TOPOLOGY_OPERATIONS:
        raise ValueError(f"Unsupported topology operation: {request.operation}")

    if len(request.selection_indices) > MAX_SELECTION_INDICES:
        raise ValueError(f"selection_indices must not exceed {MAX_SELECTION_INDICES} entries")
    indices: list[int] = []
    for idx in request.selection_indices:
        if isinstance(idx, bool) or not isinstance(idx, int) or idx < 0:
            raise ValueError(f"selection index must be a non-negative integer, got {idx!r}")
        indices.append(idx)

    if isinstance(request.offset, bool) or not isinstance(request.offset, (int, float)):
        raise ValueError("offset must be numeric")
    offset = float(request.offset)
    if not math.isfinite(offset) or not MIN_BEVEL_OFFSET <= offset <= MAX_BEVEL_OFFSET:
        raise ValueError(f"offset must be between {MIN_BEVEL_OFFSET} and {MAX_BEVEL_OFFSET}, got {request.offset}")

    if isinstance(request.cuts, bool) or not isinstance(request.cuts, int):
        raise ValueError("cuts must be an integer")
    if not MIN_TOPOLOGY_CUTS <= request.cuts <= MAX_TOPOLOGY_CUTS:
        raise ValueError(f"cuts must be between {MIN_TOPOLOGY_CUTS} and {MAX_TOPOLOGY_CUTS}, got {request.cuts}")

    if isinstance(request.segments, bool) or not isinstance(request.segments, int):
        raise ValueError("segments must be an integer")
    if not MIN_TOPOLOGY_SEGMENTS <= request.segments <= MAX_TOPOLOGY_SEGMENTS:
        raise ValueError(
            f"segments must be between {MIN_TOPOLOGY_SEGMENTS} and {MAX_TOPOLOGY_SEGMENTS}, got {request.segments}"
        )

    return object_name, operation, tuple(indices), offset, request.cuts, request.segments


def validate_cleanup_request(request: MeshCleanupRequestVO) -> tuple[str, str, float, int]:
    """Validate FR-Modeling-004 mesh cleanup parameters."""
    object_name = validate_object_name(request.object_name)
    operation = str(request.operation).strip().lower()
    if operation not in ALLOWED_CLEANUP_OPERATIONS:
        raise ValueError(f"Unsupported cleanup operation: {request.operation}")

    if isinstance(request.merge_distance, bool) or not isinstance(request.merge_distance, (int, float)):
        raise ValueError("merge_distance must be numeric")
    merge_distance = float(request.merge_distance)
    if not math.isfinite(merge_distance) or not MIN_MERGE_DISTANCE <= merge_distance <= MAX_MERGE_DISTANCE:
        raise ValueError(
            f"merge_distance must be between {MIN_MERGE_DISTANCE} and {MAX_MERGE_DISTANCE}, got {request.merge_distance}"
        )

    if isinstance(request.sides, bool) or not isinstance(request.sides, int):
        raise ValueError("sides must be an integer")
    if not MIN_CLEANUP_SIDES <= request.sides <= MAX_CLEANUP_SIDES:
        raise ValueError(f"sides must be between {MIN_CLEANUP_SIDES} and {MAX_CLEANUP_SIDES}, got {request.sides}")

    return object_name, operation, merge_distance, request.sides


def validate_normals_request(request: MeshNormalsRequestVO) -> tuple[str, str, float | None]:
    """Validate FR-Modeling-005 normals parameters."""
    object_name = validate_object_name(request.object_name)
    operation = str(request.operation).strip().lower()
    if operation not in ALLOWED_NORMALS_OPERATIONS:
        raise ValueError(f"Unsupported normals operation: {request.operation}")

    angle: float | None = None
    if request.angle_degrees is not None:
        if isinstance(request.angle_degrees, bool) or not isinstance(request.angle_degrees, (int, float)):
            raise ValueError("angle_degrees must be numeric")
        angle = float(request.angle_degrees)
        if not math.isfinite(angle) or not MIN_AUTO_SMOOTH_ANGLE <= angle <= MAX_AUTO_SMOOTH_ANGLE:
            raise ValueError(
                f"angle_degrees must be between {MIN_AUTO_SMOOTH_ANGLE} and {MAX_AUTO_SMOOTH_ANGLE}, got {angle}"
            )

    return object_name, operation, angle


def validate_mesh_transform_request(
    request: MeshTransformRequestVO,
) -> tuple[str, str, tuple[float, float, float], str, str]:
    """Validate FR-Modeling-006 mesh transform parameters."""
    object_name = validate_object_name(request.object_name)
    operation = str(request.operation).strip().lower()
    if operation not in ALLOWED_MESH_TRANSFORM_OPERATIONS:
        raise ValueError(f"Unsupported mesh transform operation: {request.operation}")

    vector = validate_finite_vector3(request.vector, label="vector", allow_zero=True)
    origin_type = str(request.origin_type).strip().upper()
    if origin_type not in ALLOWED_ORIGIN_TYPES:
        raise ValueError(f"Unsupported origin_type: {request.origin_type}")

    axis = str(request.axis).strip().upper()
    if axis not in ALLOWED_SYMMETRIZE_AXES:
        raise ValueError(f"Unsupported symmetrize axis: {request.axis}")

    if operation == "transform_geometry" and all(v == 0.0 for v in vector):
        raise ValueError("transform_geometry requires a non-zero scale/translation vector")

    return object_name, operation, vector, origin_type, axis


def validate_object_transform_request(
    request: ObjectTransformRequestVO,
    expect_operation: str,
) -> tuple[
    str, tuple[float, float, float] | None, tuple[float, float, float] | None, tuple[float, float, float] | None
]:
    """Validate FR-Modeling-007 object transform parameters."""
    object_name = validate_object_name(request.object_name)

    location: tuple[float, float, float] | None = None
    rotation: tuple[float, float, float] | None = None
    scale: tuple[float, float, float] | None = None

    if request.location is not None:
        location = validate_finite_vector3(request.location, label="location", allow_zero=True)
    if request.rotation is not None:
        rotation = validate_finite_vector3(request.rotation, label="rotation", allow_zero=True)
    if request.scale is not None:
        scale = validate_finite_vector3(request.scale, label="scale", allow_zero=False)

    if expect_operation == "set_object_transform" and (location is None and rotation is None and scale is None):
        raise ValueError("set_object_transform requires at least one of location, rotation, or scale")

    return object_name, location, rotation, scale


def validate_modifier_request(
    request: ModifierRequestVO,
) -> tuple[str, str, str, str, dict[str, object]]:
    """Validate FR-Modeling-008 modifier lifecycle parameters."""
    object_name = validate_object_name(request.object_name)
    action = str(request.action).strip().lower()
    if action not in ALLOWED_MODIFIER_ACTIONS:
        raise ValueError(f"Unsupported modifier action: {request.action}")

    modifier_type = str(request.modifier_type).strip().upper()
    if modifier_type not in ALLOWED_MODIFIER_TYPES:
        raise ValueError(f"Unsupported modifier_type: {request.modifier_type}")

    modifier_name = str(request.modifier_name).strip()
    parameters = dict(request.parameters) if request.parameters else {}

    # Enforce bounded parameters against the modifier type
    if modifier_type == "SUBSURF" and "levels" in parameters:
        levels = parameters["levels"]
        if (
            isinstance(levels, bool)
            or not isinstance(levels, int)
            or not MIN_SUBSURF_LEVELS <= levels <= MAX_SUBSURF_LEVELS
        ):
            raise ValueError(
                f"SUBSURF 'levels' must be between {MIN_SUBSURF_LEVELS} and {MAX_SUBSURF_LEVELS}, got {levels!r}"
            )
    if modifier_type == "ARRAY" and "count" in parameters:
        count = parameters["count"]
        if isinstance(count, bool) or not isinstance(count, int) or not MIN_ARRAY_COUNT <= count <= MAX_ARRAY_COUNT:
            raise ValueError(f"ARRAY 'count' must be between {MIN_ARRAY_COUNT} and {MAX_ARRAY_COUNT}, got {count!r}")
    if modifier_type == "SOLIDIFY" and "thickness" in parameters:
        thickness = parameters["thickness"]
        if (
            isinstance(thickness, bool)
            or not isinstance(thickness, (int, float))
            or not MIN_SOLIDIFY_THICKNESS <= float(thickness) <= MAX_SOLIDIFY_THICKNESS
        ):
            raise ValueError(
                f"SOLIDIFY 'thickness' must be between {MIN_SOLIDIFY_THICKNESS} and {MAX_SOLIDIFY_THICKNESS}, got {thickness!r}"
            )

    return object_name, action, modifier_name, modifier_type, parameters


def validate_uv_layout_request(
    request: UvLayoutRequestVO,
) -> tuple[str, str, str, float, float]:
    """Validate FR-Modeling-009 UV layout parameters."""
    object_name = validate_object_name(request.object_name)
    method = str(request.method).strip().upper()
    if method not in ALLOWED_UV_METHODS:
        raise ValueError(f"Unsupported UV method: {request.method}")

    uv_layer_name = str(request.uv_layer_name).strip()
    if len(uv_layer_name) > MAX_UV_LAYER_NAME_LENGTH or not uv_layer_name:
        raise ValueError(f"uv_layer_name must be 1..{MAX_UV_LAYER_NAME_LENGTH} chars, got {len(uv_layer_name)}")

    # angle_limit and island_margin are only consumed by UNWRAP/SMART_PROJECT/
    # CUBE_PROJECT/PACK_ISLANDS.  CREATE_LAYER ignores both, so skip bounds.
    angle_limit: float
    island_margin: float
    if method == "CREATE_LAYER":
        angle_limit = (
            float(request.angle_limit)
            if isinstance(request.angle_limit, (int, float)) and not isinstance(request.angle_limit, bool)
            else 0.0
        )
        island_margin = (
            float(request.island_margin)
            if isinstance(request.island_margin, (int, float)) and not isinstance(request.island_margin, bool)
            else 0.0
        )
    else:
        if isinstance(request.angle_limit, bool) or not isinstance(request.angle_limit, (int, float)):
            raise ValueError("angle_limit must be numeric")
        angle_limit = float(request.angle_limit)
        if not math.isfinite(angle_limit) or not MIN_UV_ANGLE_LIMIT <= angle_limit <= MAX_UV_ANGLE_LIMIT:
            raise ValueError(
                f"angle_limit must be between {MIN_UV_ANGLE_LIMIT} and {MAX_UV_ANGLE_LIMIT}, got {request.angle_limit}"
            )

        if isinstance(request.island_margin, bool) or not isinstance(request.island_margin, (int, float)):
            raise ValueError("island_margin must be numeric")
        island_margin = float(request.island_margin)
        if not math.isfinite(island_margin) or not MIN_UV_ISLAND_MARGIN <= island_margin <= MAX_UV_ISLAND_MARGIN:
            raise ValueError(
                f"island_margin must be between {MIN_UV_ISLAND_MARGIN} and {MAX_UV_ISLAND_MARGIN}, got {request.island_margin}"
            )

    return object_name, method, uv_layer_name, angle_limit, island_margin


def validate_vertex_attribute_request(
    request: VertexAttributeRequestVO,
) -> tuple[str, str, str, str, tuple[int, ...], float]:
    """Validate FR-Modeling-010 vertex attribute parameters."""
    object_name = validate_object_name(request.object_name)
    name = str(request.name).strip()
    if not name or len(name) > MAX_ATTRIBUTE_NAME_LENGTH:
        raise ValueError(f"attribute name must be 1..{MAX_ATTRIBUTE_NAME_LENGTH} chars, got {len(name)}")

    domain = str(request.domain).strip().upper()
    if domain not in ALLOWED_ATTRIBUTE_DOMAINS:
        raise ValueError(f"Unsupported attribute domain: {request.domain}")

    data_type = str(request.data_type).strip().upper()
    if data_type not in ALLOWED_ATTRIBUTE_DATA_TYPES:
        raise ValueError(f"Unsupported attribute data_type: {request.data_type}")

    indices: list[int] = []
    for idx in request.indices:
        if isinstance(idx, bool) or not isinstance(idx, int) or idx < 0:
            raise ValueError(f"vertex index must be a non-negative integer, got {idx!r}")
        indices.append(idx)

    if isinstance(request.weight, bool) or not isinstance(request.weight, (int, float)):
        raise ValueError("weight must be numeric")
    weight = float(request.weight)
    if not math.isfinite(weight) or not MIN_VERTEX_WEIGHT <= weight <= MAX_VERTEX_WEIGHT:
        raise ValueError(f"weight must be between {MIN_VERTEX_WEIGHT} and {MAX_VERTEX_WEIGHT}, got {request.weight}")

    return object_name, name, domain, data_type, tuple(indices), weight
